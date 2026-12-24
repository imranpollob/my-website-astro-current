// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console, Vm} from "forge-std/Test.sol";
import {EntryPoint} from "account-abstraction/core/EntryPoint.sol";
import {IEntryPoint} from "account-abstraction/interfaces/IEntryPoint.sol";
import {PackedUserOperation as EpUserOp} from "account-abstraction/interfaces/PackedUserOperation.sol";
import {PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {AliceAccount, AccountFactory} from "../src/AliceAccount.sol";
import {LooseFactory} from "../src/LooseFactory.sol";

contract Shop {
    event Paid(address from, uint256 amount);

    receive() external payable {
        emit Paid(msg.sender, msg.value);
    }
}

/// The same account, but it logs when its check runs, so the test can see the order.
contract LoudAccount is AliceAccount {
    event Checked(address account);

    

    function validateUserOp(PackedUserOperation calldata userOp, bytes32 userOpHash, uint256 missingAccountFunds)
        public
        override
        returns (uint256)
    {
        emit Checked(address(this));
        return super.validateUserOp(userOp, userOpHash, missingAccountFunds);
    }
}

contract UserOpTest is Test {
    EntryPoint ep = EntryPoint(payable(address(ERC4337Utils.ENTRYPOINT_V08)));
    AccountFactory factory;
    Shop bob;

    address alice;
    uint256 aliceKey;
    address mallory;
    uint256 malloryKey;
    address payable bundler = payable(makeAddr("bundler"));

    uint128 constant VERIFY_GAS = 500_000;
    uint128 constant CALL_GAS = 60_000;
    uint256 constant PRE_GAS = 50_000;
    uint128 constant TIP = 1 gwei;
    uint128 constant MAX_FEE = 20 gwei;
    bytes32 constant SALT = bytes32(uint256(1));

    struct OpReceipt {
        bool success;
        uint256 cost;
        uint256 gas;
    }

    function setUp() public {
        deployCodeTo("EntryPoint.sol:EntryPoint", "", address(ep));
        (alice, aliceKey) = makeAddrAndKey("alice");
        (mallory, malloryKey) = makeAddrAndKey("mallory");
        factory = new AccountFactory();
        bob = new Shop();
        vm.fee(10 gwei);
    }

    // ---------- helpers ----------
    function _op(address sender, uint256 nonce, bytes memory initCode, bytes memory callData, uint256 key)
        internal
        view
        returns (PackedUserOperation memory op)
    {
        op.sender = sender;
        op.nonce = nonce;
        op.initCode = initCode;
        op.callData = callData;
        op.accountGasLimits = bytes32((uint256(VERIFY_GAS) << 128) | CALL_GAS);
        op.preVerificationGas = PRE_GAS;
        op.gasFees = bytes32((uint256(TIP) << 128) | MAX_FEE);
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, ep.getUserOpHash(_abi(op)));
        op.signature = abi.encodePacked(r, s, v);
    }

    function _abi(PackedUserOperation memory op) internal pure returns (EpUserOp memory out) {
        return abi.decode(abi.encode(op), (EpUserOp));
    }

    function _send(PackedUserOperation[] memory ops) internal {
        EpUserOp[] memory list = new EpUserOp[](ops.length);
        for (uint256 i; i < ops.length; i++) {
            list[i] = _abi(ops[i]);
        }
        vm.prank(bundler, bundler);
        ep.handleOps(list, bundler);
    }

    function _one(PackedUserOperation memory op) internal pure returns (PackedUserOperation[] memory ops) {
        ops = new PackedUserOperation[](1);
        ops[0] = op;
    }

    function _init(address owner) internal view returns (bytes memory) {
        return abi.encodePacked(address(factory), abi.encodeCall(factory.createAccount, (owner, SALT)));
    }

    function _pay(uint256 amount) internal view returns (bytes memory) {
        return abi.encodeCall(AliceAccount.execute, (address(bob), amount, ""));
    }

    function _receipts(uint256 n) internal returns (OpReceipt[] memory out) {
        Vm.Log[] memory logs = vm.getRecordedLogs();
        out = new OpReceipt[](n);
        uint256 k;
        for (uint256 i; i < logs.length; i++) {
            if (logs[i].topics[0] == IEntryPoint.UserOperationEvent.selector) {
                (, bool ok, uint256 cost, uint256 used) = abi.decode(logs[i].data, (uint256, bool, uint256, uint256));
                out[k++] = OpReceipt(ok, cost, used);
            }
        }
        assertEq(k, n);
    }

    function _first() internal returns (address account, PackedUserOperation memory op) {
        account = factory.getAddress(alice, SALT);
        vm.deal(account, 1 ether);
        op = _op(account, 0, _init(alice), _pay(0.3 ether), aliceKey);
    }

    // ---------- tests ----------

    /// Alice's first operation: the account does not exist yet, one operation builds it and pays.
    function testFirstOperationDeploysAndPays() public {
        (address account, PackedUserOperation memory op) = _first();
        assertEq(account.code.length, 0);
        assertEq(account.balance, 1 ether);

        vm.recordLogs();
        _send(_one(op));
        OpReceipt memory r = _receipts(1)[0];

        assertTrue(r.success);
        assertGt(account.code.length, 0);
        assertEq(AliceAccount(payable(account)).signer(), alice);
        assertEq(address(bob).balance, 0.3 ether);
        uint256 prefund = (uint256(VERIFY_GAS) + CALL_GAS + PRE_GAS) * MAX_FEE;
        assertEq(bundler.balance, r.cost);
        assertEq(ep.balanceOf(account), prefund - r.cost);
        assertEq(account.balance, 1 ether - 0.3 ether - prefund);
        assertEq(account.balance + ep.balanceOf(account), 0.7 ether - r.cost);
        assertEq(ep.getNonce(account, 0), 1);
        assertLt(r.cost, prefund);
        assertEq(r.cost, r.gas * (10 gwei + TIP));

        console.log("account", account);
        console.log("first.start_wei", uint256(1 ether));
        console.log("first.pay_wei", uint256(0.3 ether));
        console.log("first.prefund_wei", prefund);
        console.log("first.cost_wei", r.cost);
        console.log("first.deposit_wei", ep.balanceOf(account));
        console.log("first.balance_wei", account.balance);
        console.log("first.gas", r.gas);
    }

    /// Two loops: every account is checked before any call runs.
    function testAllChecksRunBeforeAnyCall() public {
        LoudAccount a = new LoudAccount();
        a.init(alice);
        LoudAccount b = new LoudAccount();
        b.init(mallory);
        vm.deal(address(a), 1 ether);
        vm.deal(address(b), 1 ether);
        PackedUserOperation[] memory ops = new PackedUserOperation[](2);
        ops[0] = _op(address(a), 0, "", _pay(0.1 ether), aliceKey);
        ops[1] = _op(address(b), 0, "", _pay(0.2 ether), malloryKey);
        vm.recordLogs();
        _send(ops);
        Vm.Log[] memory logs = vm.getRecordedLogs();
        bytes32[6] memory want = [
            LoudAccount.Checked.selector,
            LoudAccount.Checked.selector,
            IEntryPoint.BeforeExecution.selector,
            Shop.Paid.selector,
            IEntryPoint.UserOperationEvent.selector,
            Shop.Paid.selector
        ];
        uint256 k;
        for (uint256 i; i < logs.length && k < 6; i++) {
            if (logs[i].topics[0] == want[k]) k++;
            else if (logs[i].topics[0] == Shop.Paid.selector) revert("a call ran early");
        }
        assertEq(k, 6);
        console.log("bundle.ops", ops.length);
    }

    /// One failed check reverts the whole bundle, including the good operation.
    function testOneBadSignatureRevertsTheBundle() public {
        AliceAccount a = new AliceAccount();
        a.init(alice);
        AliceAccount b = new AliceAccount();
        b.init(alice);
        vm.deal(address(a), 1 ether);
        vm.deal(address(b), 1 ether);
        PackedUserOperation[] memory ops = new PackedUserOperation[](2);
        ops[0] = _op(address(a), 0, "", _pay(0.1 ether), aliceKey);
        ops[1] = _op(address(b), 0, "", _pay(0.1 ether), malloryKey);
        EpUserOp[] memory list = new EpUserOp[](2);
        list[0] = _abi(ops[0]);
        list[1] = _abi(ops[1]);
        vm.expectRevert(abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 1, "AA24 signature error"));
        vm.prank(bundler, bundler);
        ep.handleOps(list, bundler);
        assertEq(address(bob).balance, 0);
    }

    /// The bundle transaction succeeds, but Alice's own call reverts. She still pays.
    function testBundleSucceedsWhileTheCallFails() public {
        (address account, PackedUserOperation memory first) = _first();
        _send(_one(first));
        uint256 held = account.balance + ep.balanceOf(account);
        uint256 paidBefore = bundler.balance;

        PackedUserOperation memory op = _op(account, 1, "", _pay(5 ether), aliceKey);
        vm.recordLogs();
        _send(_one(op)); // does not revert
        OpReceipt memory r = _receipts(1)[0];

        assertFalse(r.success);
        assertEq(address(bob).balance, 0.3 ether);
        assertEq(ep.getNonce(account, 0), 2);
        assertEq(bundler.balance - paidBefore, r.cost);
        assertEq(account.balance + ep.balanceOf(account), held - r.cost);
        assertGt(r.cost, 0);
        console.log("fail.ask_wei", uint256(5 ether));
        console.log("fail.cost_wei", r.cost);
    }

    /// Nonces have lanes: a key and a sequence. A used one is refused.
    function testNonceLanes() public {
        (address account, PackedUserOperation memory first) = _first();
        _send(_one(first));
        uint192 lane = 7;
        assertEq(ep.getNonce(account, 0), 1);
        assertEq(ep.getNonce(account, lane), uint256(lane) << 64);

        PackedUserOperation memory side = _op(account, uint256(lane) << 64, "", _pay(0.01 ether), aliceKey);
        _send(_one(side));
        assertEq(ep.getNonce(account, lane), (uint256(lane) << 64) + 1);
        assertEq(ep.getNonce(account, 0), 1);

        vm.expectRevert(abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 0, "AA25 invalid account nonce"));
        this.sendOne(side);
        console.log("nonce.lane", uint256(lane));
    }

    function sendOne(PackedUserOperation memory op) external {
        _send(_one(op));
    }

    /// The hash covers the chain and the EntryPoint address.
    function testHashIsBoundToChainAndEntryPoint() public {
        (, PackedUserOperation memory op) = _first();
        uint256 home = block.chainid;
        bytes32 here = ep.getUserOpHash(_abi(op));
        bytes memory signature = op.signature;
        op.signature = hex"00";
        assertEq(ep.getUserOpHash(_abi(op)), here); // the signature is not part of the hash
        op.signature = signature;
        op.callData = _pay(0.4 ether);
        assertTrue(ep.getUserOpHash(_abi(op)) != here); // any other field is
        op.callData = _pay(0.3 ether);
        vm.chainId(home + 1);
        bytes32 there = ep.getUserOpHash(_abi(op));
        assertTrue(here != there);
        vm.chainId(home);
        address other = address(0xE9);
        deployCodeTo("EntryPoint.sol:EntryPoint", "", other);
        assertTrue(EntryPoint(payable(other)).getUserOpHash(_abi(op)) != here);
    }

    function testFactoryRefusesADirectCall() public {
        vm.expectRevert(AccountFactory.OnlyEntryPointPath.selector);
        factory.createAccount(alice, SALT);
    }

    /// Mallory cannot take Alice's address from the good factory.
    function testGoodFactoryGivesMalloryAnotherAddress() public {
        address account = factory.getAddress(alice, SALT);
        vm.deal(account, 1 ether);
        assertTrue(factory.getAddress(mallory, SALT) != account);
        PackedUserOperation memory op = _op(account, 0, _init(mallory), _pay(0.3 ether), malloryKey);
        vm.expectRevert(abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 0, "AA14 initCode must return sender"));
        this.sendOne(op);
        assertEq(account.balance, 1 ether);
    }

    /// The broken factory: the owner is not part of the address, so Mallory gets there first.
    function testLooseFactoryLetsMalloryTakeTheAddress() public {
        LooseFactory loose = new LooseFactory();
        address account = loose.getAddress(SALT); // the address Alice published
        vm.deal(account, 1 ether);
        bytes memory init = abi.encodePacked(address(loose), abi.encodeCall(loose.createAccount, (mallory, SALT)));
        bytes memory call = abi.encodeCall(AliceAccount.execute, (mallory, 0.9 ether, ""));
        _send(_one(_op(account, 0, init, call, malloryKey)));
        assertEq(AliceAccount(payable(account)).signer(), mallory);
        assertEq(mallory.balance, 0.9 ether);
        console.log("loose.taken_wei", mallory.balance);
    }
}
