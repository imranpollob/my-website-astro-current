// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {EntryPoint} from "account-abstraction/core/EntryPoint.sol";
import {IEntryPoint} from "account-abstraction/interfaces/IEntryPoint.sol";
import {PackedUserOperation as EpUserOp} from "account-abstraction/interfaces/PackedUserOperation.sol";
import {PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {Switch, TinyAccount, PlainAccount, SwitchAccount, ClockAccount, ExactBlockAccount, DeadlineAccount} from "../src/Accounts.sol";

contract RulesTest is Test {
    EntryPoint ep = EntryPoint(payable(address(ERC4337Utils.ENTRYPOINT_V08)));
    address payable bundler = payable(makeAddr("bundler"));
    address payable bob = payable(makeAddr("bob"));
    address mallory;
    uint256 malloryKey;
    address alice;
    uint256 aliceKey;

    function setUp() public {
        deployCodeTo("EntryPoint.sol:EntryPoint", "", address(ep));
        (alice, aliceKey) = makeAddrAndKey("alice");
        (mallory, malloryKey) = makeAddrAndKey("mallory");
        vm.fee(10 gwei);
        vm.warp(1000);
    }

    function _op(TinyAccount account, uint256 key, uint256 pay) internal returns (EpUserOp memory out) {
        vm.deal(address(account), 1 ether);
        PackedUserOperation memory op;
        op.sender = address(account);
        op.callData = abi.encodeCall(TinyAccount.execute, (bob, pay));
        op.accountGasLimits = bytes32((uint256(200_000) << 128) | 60_000);
        op.preVerificationGas = 50_000;
        op.gasFees = bytes32((uint256(1 gwei) << 128) | 20 gwei);
        out = abi.decode(abi.encode(op), (EpUserOp));
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, ep.getUserOpHash(out));
        out.signature = abi.encodePacked(r, s, v);
    }

    function _send(EpUserOp[] memory ops) internal {
        vm.prank(bundler, bundler);
        ep.handleOps(ops, bundler);
    }

    function _one(EpUserOp memory op) internal pure returns (EpUserOp[] memory ops) {
        ops = new EpUserOp[](1);
        ops[0] = op;
    }

    /// Passes a dry run, then one write by Mallory sinks the whole bundle, Alice's payment included.
    function testOneFlipSinksTheBundle() public {
        vm.startPrank(mallory);
        Switch flag = new Switch();
        vm.stopPrank();

        EpUserOp[] memory ops = new EpUserOp[](4);
        ops[0] = _op(new PlainAccount(alice), aliceKey, 0.3 ether);
        for (uint256 i = 1; i < 4; i++) {
            ops[i] = _op(new SwitchAccount(mallory, flag), malloryKey, 0);
        }

        uint256 dryRun = vm.snapshotState();
        _send(ops);
        assertEq(bob.balance, 0.3 ether);
        vm.revertToState(dryRun);

        vm.prank(mallory);
        flag.set(false);

        vm.prank(bundler, bundler);
        uint256 before = gasleft();
        (bool ok, bytes memory err) = address(ep).call(abi.encodeCall(ep.handleOps, (ops, bundler)));
        uint256 burnt = before - gasleft();

        assertFalse(ok);
        assertEq(err, abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 1, "AA24 signature error"));
        assertEq(bob.balance, 0);
        assertEq(bundler.balance, 0);
        console.log("flip.ops", ops.length);
        console.log("flip.burnt_gas", burnt);
    }

    /// The contract on chain takes a clock reading check. Only bundlers refuse it.
    function testEntryPointAcceptsAClockReadingCheck() public {
        _send(_one(_op(new ClockAccount(alice, 2000), aliceKey, 0.3 ether)));
        assertEq(bob.balance, 0.3 ether);
        console.log("clock.entrypoint_accepts", uint256(1));
    }

    /// Passes in the trial block, fails one block later with nobody touching anything.
    function testExactBlockCheckFailsOneBlockLater() public {
        EpUserOp[] memory trial = _one(_op(new ExactBlockAccount(alice), aliceKey, 0.3 ether));
        EpUserOp[] memory later = _one(_op(new ExactBlockAccount(alice), aliceKey, 0.3 ether));
        vm.roll(12345);
        _send(trial);
        assertEq(bob.balance, 0.3 ether);
        console.log("exact.trial_block", block.number);

        vm.roll(block.number + 1);
        vm.prank(bundler, bundler);
        vm.expectPartialRevert(IEntryPoint.FailedOpWithRevert.selector);
        ep.handleOps(later, bundler);
        console.log("exact.chain_block", block.number);
    }

    function testDeadlineIsCheckedByTheEntryPoint() public {
        _send(_one(_op(new DeadlineAccount(alice, 2000), aliceKey, 0.3 ether)));
        assertEq(bob.balance, 0.3 ether);

        EpUserOp[] memory late = _one(_op(new DeadlineAccount(alice, 2000), aliceKey, 0.3 ether));
        vm.warp(2001);
        vm.expectRevert(abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 0, "AA22 expired or not due"));
        _send(late);
        console.log("deadline.late_refused", uint256(1));
    }
}
