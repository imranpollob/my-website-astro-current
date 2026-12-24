// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {console} from "forge-std/Test.sol";
import {EntryPoint} from "account-abstraction/core/EntryPoint.sol";
import {IEntryPoint} from "account-abstraction/interfaces/IEntryPoint.sol";
import {PackedUserOperation as EpUserOp} from "account-abstraction/interfaces/PackedUserOperation.sol";
import {PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {RecoverableAccount} from "../src/RecoverableAccount.sol";
import {PasskeyTest} from "./Base.sol";

contract RecoveryTest is PasskeyTest {
    EntryPoint ep = EntryPoint(payable(address(ERC4337Utils.ENTRYPOINT_V08)));
    RecoverableAccount wallet;

    Passkey phone; // Alice's first passkey, on the phone she will lose
    Passkey newPhone;
    Passkey laptop;
    Passkey mallory;

    address bob = makeAddr("bob"); // a friend
    address spare = makeAddr("spare"); // Alice's own spare device
    address service = makeAddr("service"); // the wallet company's recovery service
    address shop = makeAddr("shop");
    address payable bundler = payable(makeAddr("bundler"));

    function setUp() public {
        deployCodeTo("EntryPoint.sol:EntryPoint", "", address(ep));
        phone = _passkey("alice phone");
        newPhone = _passkey("alice new phone");
        laptop = _passkey("alice laptop");
        mallory = _passkey("mallory");
        wallet = new RecoverableAccount(_id(phone), [bob, spare, service]);
        vm.deal(address(wallet), 3 ether);
        vm.fee(10 gwei);
        vm.warp(1_800_000_000);
    }

    // ---------- helpers ----------
    function _run(Passkey memory k, bytes memory callData) internal {
        PackedUserOperation memory op;
        op.sender = address(wallet);
        op.nonce = ep.getNonce(address(wallet), 0);
        op.callData = callData;
        op.accountGasLimits = bytes32((uint256(2_000_000) << 128) | 200_000); // no P-256 precompile at prague
        op.preVerificationGas = 50_000;
        op.gasFees = bytes32((uint256(1 gwei) << 128) | 20 gwei);
        bytes32 hash = ep.getUserOpHash(abi.decode(abi.encode(op), (EpUserOp)));
        op.signature = abi.encode(k.qx, k.qy, _assertion(k, hash, "https://wallet.example", 0x05));
        EpUserOp[] memory ops = new EpUserOp[](1);
        ops[0] = abi.decode(abi.encode(op), (EpUserOp));
        vm.prank(bundler, bundler);
        ep.handleOps(ops, bundler);
    }

    function _refused(Passkey memory k) internal {
        vm.expectRevert(abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 0, "AA24 signature error"));
        this.runExternal(k, abi.encodeCall(RecoverableAccount.execute, (shop, 0.1 ether)));
    }

    function runExternal(Passkey memory k, bytes memory callData) external {
        _run(k, callData);
    }

    function _approve(address guardian, Passkey memory k) internal {
        vm.prank(guardian);
        wallet.approveRecovery(_id(k));
    }

    // ---------- tests ----------
    function test_OneGuardianIsNotEnough() public {
        _approve(bob, newPhone);
        assertEq(wallet.readyAt(), 0);
        vm.prank(bob);
        vm.expectRevert(RecoverableAccount.AlreadyApproved.selector);
        wallet.approveRecovery(_id(newPhone)); // the same guardian twice does not count
        vm.warp(block.timestamp + 100 days);
        vm.expectRevert(RecoverableAccount.TooEarly.selector);
        wallet.finishRecovery();
    }

    function test_TrustedKeyWithAnotherSignatureIsRefused() public {
        // names Alice's public key, but Mallory's secret signs
        _refused(Passkey(mallory.secret, phone.qx, phone.qy));
    }

    function test_RecoveryDropsEveryOldPasskey() public {
        _run(phone, abi.encodeCall(RecoverableAccount.addPasskey, (_id(laptop))));
        _approve(bob, newPhone);
        _approve(service, newPhone);
        vm.warp(block.timestamp + 48 hours);
        wallet.finishRecovery();
        assertFalse(wallet.isPasskey(_id(phone)));
        assertFalse(wallet.isPasskey(_id(laptop)));
        _refused(phone);
        _refused(laptop);
    }

    function test_ApprovalsCountPerNewKey() public {
        _approve(bob, newPhone);
        _approve(service, mallory); // a different key: the two do not add up
        assertEq(wallet.readyAt(), 0);
    }

    function test_StrangerCannotApprove() public {
        vm.prank(makeAddr("stranger"));
        vm.expectRevert(RecoverableAccount.NotGuardian.selector);
        wallet.approveRecovery(_id(mallory));
    }

    function test_RecoveryAfterTheWait() public {
        uint256 before = address(wallet).balance;
        _approve(bob, newPhone);
        _approve(service, newPhone);
        uint256 readyAt = wallet.readyAt();
        assertEq(readyAt, block.timestamp + 48 hours);

        vm.warp(readyAt - 1);
        vm.expectRevert(RecoverableAccount.TooEarly.selector);
        wallet.finishRecovery();
        assertTrue(wallet.isPasskey(_id(phone))); // the old key still counts while we wait

        vm.warp(readyAt);
        vm.prank(makeAddr("anyone"));
        wallet.finishRecovery();
        assertTrue(wallet.isPasskey(_id(newPhone)));
        assertFalse(wallet.isPasskey(_id(phone)));
        assertEq(address(wallet).balance, before); // same address, same money

        _refused(phone);
        _run(newPhone, abi.encodeCall(RecoverableAccount.execute, (shop, 0.1 ether)));
        assertEq(shop.balance, 0.1 ether);

        console.log("walk.balance_milli", before / 1e15);
        console.log("walk.guardians", uint256(3));
        console.log("walk.threshold", wallet.THRESHOLD());
        console.log("walk.delay_hours", wallet.DELAY() / 3600);
    }

    function test_OwnerCancelsAFakeRecovery() public {
        _approve(bob, mallory); // fooled by a "lost my phone" message
        _approve(service, mallory); // fooled too
        assertEq(wallet.pendingKey(), _id(mallory));

        vm.warp(block.timestamp + 20 hours);
        _run(phone, abi.encodeCall(RecoverableAccount.cancelRecovery, ()));
        assertEq(wallet.readyAt(), 0);
        vm.warp(block.timestamp + 100 days);
        vm.expectRevert(RecoverableAccount.TooEarly.selector);
        wallet.finishRecovery();

        // the old approvals are gone: one fresh one does not restart it
        _approve(spare, mallory);
        assertEq(wallet.readyAt(), 0);
        assertTrue(wallet.isPasskey(_id(phone)));
        console.log("cancel.at_hours", uint256(20));
    }

    function test_NobodyCancelsSoMalloryGetsIn() public {
        _approve(bob, mallory);
        _approve(service, mallory);
        vm.warp(block.timestamp + 48 hours);
        wallet.finishRecovery();
        assertTrue(wallet.isPasskey(_id(mallory)));
        _refused(phone);
        console.log("silent.mallory_in", uint256(1));
    }

    function test_StolenKeySpendsNowAndCanCancel() public {
        _approve(bob, newPhone);
        _approve(spare, newPhone);
        // Mallory has the current passkey (the phone and its unlock)
        _run(phone, abi.encodeCall(RecoverableAccount.execute, (mallory_(), 1 ether)));
        assertEq(mallory_().balance, 1 ether); // no wait for an ordinary payment
        _run(phone, abi.encodeCall(RecoverableAccount.cancelRecovery, ()));
        assertEq(wallet.readyAt(), 0);
        console.log("stolen.paid_at_once", uint256(1));
        console.log("stolen.cancelled", uint256(1));
    }

    function mallory_() internal returns (address) {
        return makeAddr("mallory wallet");
    }

    function test_GuardianChangesWait() public {
        _run(phone, abi.encodeCall(RecoverableAccount.queueGuardian, (bob, false)));
        assertTrue(wallet.isGuardian(bob)); // nothing changed yet
        vm.expectRevert(RecoverableAccount.TooEarly.selector);
        wallet.applyGuardian(bob, false);

        _run(phone, abi.encodeCall(RecoverableAccount.cancelGuardian, (bob, false)));
        vm.warp(block.timestamp + 48 hours);
        vm.expectRevert(RecoverableAccount.TooEarly.selector);
        wallet.applyGuardian(bob, false);
        assertTrue(wallet.isGuardian(bob));
        console.log("change.cancelled", uint256(1));
    }

    function test_UncancelledChangeAppliesAndClearsPending() public {
        _run(phone, abi.encodeCall(RecoverableAccount.queueGuardian, (bob, false)));
        vm.warp(block.timestamp + 48 hours);
        _approve(spare, newPhone);
        _approve(service, newPhone);
        wallet.applyGuardian(bob, false);
        assertFalse(wallet.isGuardian(bob));
        assertEq(wallet.readyAt(), 0); // a new guardian set starts over
    }

    function test_RecoveryVoidsTheOldKeysQueuedChange() public {
        _run(phone, abi.encodeCall(RecoverableAccount.queueGuardian, (bob, false)));
        _approve(spare, newPhone);
        _approve(service, newPhone);
        vm.warp(block.timestamp + 48 hours);
        wallet.finishRecovery();
        vm.expectRevert(RecoverableAccount.TooEarly.selector);
        wallet.applyGuardian(bob, false);
    }

    function test_SecondPasskeyNeedsNoGuardians() public {
        _run(phone, abi.encodeCall(RecoverableAccount.addPasskey, (_id(laptop))));
        // the phone is lost: the laptop signs, and removes it
        _run(laptop, abi.encodeCall(RecoverableAccount.removePasskey, (_id(phone))));
        _refused(phone);
        assertTrue(wallet.isPasskey(_id(laptop)));
        console.log("second.no_wait", uint256(1));
    }

    function test_EverySecondPasskeyIsAlsoAWayIn() public {
        _run(phone, abi.encodeCall(RecoverableAccount.addPasskey, (_id(laptop))));
        // whoever holds either one can spend, or throw the other out
        _run(laptop, abi.encodeCall(RecoverableAccount.execute, (shop, 1 ether)));
        assertEq(shop.balance, 1 ether);
    }
}
