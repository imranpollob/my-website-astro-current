// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console, Vm} from "forge-std/Test.sol";
import {EntryPoint} from "account-abstraction/core/EntryPoint.sol";
import {IEntryPoint} from "account-abstraction/interfaces/IEntryPoint.sol";
import {PackedUserOperation as EpUserOp} from "account-abstraction/interfaces/PackedUserOperation.sol";
import {PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SwapAccount, SwapAccountFactory} from "../src/SwapAccount.sol";
import {ToyToken, ToySwap} from "../src/Toys.sol";
import {SponsorPaymaster} from "../src/SponsorPaymaster.sol";
import {TokenPaymaster} from "../src/TokenPaymaster.sol";
import {PostPayPaymaster} from "../src/PostPayPaymaster.sol";

/// The production paymaster, plus a window on the hash the backend signs.
contract Window is SponsorPaymaster {
    constructor(address backend) SponsorPaymaster(backend) {}

    function signable(PackedUserOperation calldata op, uint48 validAfter, uint48 validUntil)
        external
        view
        returns (bytes32)
    {
        return _signableUserOpHash(op, validAfter, validUntil);
    }
}

contract PaymasterTest is Test {
    EntryPoint ep = EntryPoint(payable(address(ERC4337Utils.ENTRYPOINT_V08)));
    SwapAccountFactory factory;
    Window sponsor;
    ToyToken usd;
    ToyToken other;
    ToySwap swapper;

    address alice;
    uint256 aliceKey;
    address mallory;
    uint256 malloryKey;
    address backend;
    uint256 backendKey;
    address payable bundler = payable(makeAddr("bundler"));

    uint128 constant VERIFY_GAS = 500_000;
    uint128 constant CALL_GAS = 150_000;
    uint256 constant PRE_GAS = 50_000;
    uint128 constant PM_VERIFY_GAS = 150_000;
    uint128 constant PM_POSTOP_GAS = 60_000;
    uint128 constant TIP = 1 gwei;
    uint128 constant MAX_FEE = 20 gwei;
    uint48 constant UNTIL = 1_800_000_000;
    uint256 constant DEPOSIT = 1 ether;

    struct OpResult {
        bool success;
        uint256 cost;
    }

    function setUp() public {
        deployCodeTo("EntryPoint.sol:EntryPoint", "", address(ep));
        (alice, aliceKey) = makeAddrAndKey("alice");
        (mallory, malloryKey) = makeAddrAndKey("mallory");
        (backend, backendKey) = makeAddrAndKey("backend");
        factory = new SwapAccountFactory();
        sponsor = new Window(backend);
        sponsor.deposit{value: DEPOSIT}();
        usd = new ToyToken("USD");
        other = new ToyToken("OTHER");
        swapper = new ToySwap(usd, other);
        vm.fee(10 gwei);
        vm.warp(1_700_000_000);
    }

    // ---------- helpers ----------
    function _abi(PackedUserOperation memory op) internal pure returns (EpUserOp memory out) {
        return abi.decode(abi.encode(op), (EpUserOp));
    }

    function _op(address sender, uint256 nonce, bytes memory initCode, bytes memory callData)
        internal
        pure
        returns (PackedUserOperation memory op)
    {
        op.sender = sender;
        op.nonce = nonce;
        op.initCode = initCode;
        op.callData = callData;
        op.accountGasLimits = bytes32((uint256(VERIFY_GAS) << 128) | CALL_GAS);
        op.preVerificationGas = PRE_GAS;
        op.gasFees = bytes32((uint256(TIP) << 128) | MAX_FEE);
    }

    function _userSigns(PackedUserOperation memory op, uint256 key) internal view {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, ep.getUserOpHash(_abi(op)));
        op.signature = abi.encodePacked(r, s, v);
    }

    /// The backend stamps first: paymaster address, gas limits, time window, signature.
    function _stamp(PackedUserOperation memory op, Window pm, uint256 key) internal view {
        op.paymasterAndData = abi.encodePacked(address(pm), PM_VERIFY_GAS, uint128(0), uint48(0), UNTIL);
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, pm.signable(op, 0, UNTIL));
        op.paymasterAndData = abi.encodePacked(op.paymasterAndData, r, s, v);
    }

    function _send(PackedUserOperation memory op) internal {
        EpUserOp[] memory list = new EpUserOp[](1);
        list[0] = _abi(op);
        vm.prank(bundler, bundler);
        ep.handleOps(list, bundler);
    }

    function sendExternal(PackedUserOperation memory op) external {
        _send(op);
    }

    function _expectFailed(string memory reason, PackedUserOperation memory op) internal {
        vm.expectRevert(abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 0, reason));
        this.sendExternal(op);
    }

    function _receipt() internal returns (OpResult memory out) {
        Vm.Log[] memory logs = vm.getRecordedLogs();
        for (uint256 i; i < logs.length; i++) {
            if (logs[i].topics[0] == IEntryPoint.UserOperationEvent.selector) {
                (, bool ok, uint256 cost,) = abi.decode(logs[i].data, (uint256, bool, uint256, uint256));
                return OpResult(ok, cost);
            }
        }
        revert("no receipt");
    }

    function _init(address owner) internal view returns (bytes memory) {
        return abi.encodePacked(address(factory), abi.encodeCall(factory.createAccount, (owner)));
    }

    function _batch(address to1, bytes memory data1) internal pure returns (bytes memory) {
        address[] memory to = new address[](1);
        bytes[] memory data = new bytes[](1);
        to[0] = to1;
        data[0] = data1;
        return abi.encodeCall(SwapAccount.executeBatch, (to, data));
    }

    function _swapBatch(uint256 amount) internal view returns (bytes memory) {
        address[] memory to = new address[](2);
        bytes[] memory data = new bytes[](2);
        to[0] = address(usd);
        data[0] = abi.encodeCall(IERC20.approve, (address(swapper), amount));
        to[1] = address(swapper);
        data[1] = abi.encodeCall(ToySwap.swap, (amount));
        return abi.encodeCall(SwapAccount.executeBatch, (to, data));
    }

    /// Alice is new: the account is not deployed yet, holds 50 tokens and no ether.
    function _firstSwap() internal returns (address account, PackedUserOperation memory op) {
        account = factory.getAddress(alice);
        usd.mint(account, 50e18);
        op = _op(account, 0, _init(alice), _swapBatch(50e18));
        _stamp(op, sponsor, backendKey);
        _userSigns(op, aliceKey);
    }

    function _worstCase(uint128 postOpGas) internal pure returns (uint256) {
        return (uint256(VERIFY_GAS) + CALL_GAS + PRE_GAS + PM_VERIFY_GAS + postOpGas) * MAX_FEE;
    }

    // ---------- the sponsored swap ----------
    function testFirstSwapIsPaidByThePaymaster() public {
        (address account, PackedUserOperation memory op) = _firstSwap();
        assertEq(account.code.length, 0);
        assertEq(account.balance, 0);
        uint256 before = ep.balanceOf(address(sponsor));

        vm.recordLogs();
        _send(op);
        OpResult memory r = _receipt();

        assertTrue(r.success);
        assertGt(account.code.length, 0);
        assertEq(usd.balanceOf(account), 0);
        assertEq(other.balanceOf(account), 50e18);
        assertEq(account.balance, 0);
        assertEq(ep.balanceOf(account), 0);
        assertEq(before - ep.balanceOf(address(sponsor)), r.cost);
        assertEq(bundler.balance, r.cost);
        assertLt(r.cost, _worstCase(0));
        console.log("swap.deposit_start_wei", before);
        console.log("swap.worst_wei", _worstCase(0));
        console.log("swap.cost_wei", r.cost);
        console.log("swap.deposit_end_wei", ep.balanceOf(address(sponsor)));
        console.log("swap.tokens", uint256(50));
    }

    // ---------- the stamp ----------
    function testNoStampIsRefused() public {
        (, PackedUserOperation memory op) = _firstSwap();
        op.paymasterAndData = abi.encodePacked(address(sponsor), PM_VERIFY_GAS, uint128(0), uint48(0), UNTIL);
        _userSigns(op, aliceKey);
        _expectFailed("AA34 signature error", op);
    }

    function testAnotherSignerIsRefused() public {
        (, PackedUserOperation memory op) = _firstSwap();
        _stamp(op, sponsor, malloryKey);
        _userSigns(op, aliceKey);
        _expectFailed("AA34 signature error", op);
    }

    /// Alice (or an app) changes the call after the backend signed it, then signs again.
    function testChangedCallIsRefused() public {
        (, PackedUserOperation memory op) = _firstSwap();
        op.callData = _swapBatch(49e18);
        _userSigns(op, aliceKey);
        _expectFailed("AA34 signature error", op);
    }

    /// Mallory copies Alice's stamp onto an operation of their own.
    function testStampCannotBeLifted() public {
        (, PackedUserOperation memory hers) = _firstSwap();
        address account = factory.getAddress(mallory);
        PackedUserOperation memory mine = _op(account, 0, _init(mallory), hers.callData);
        mine.paymasterAndData = hers.paymasterAndData;
        _userSigns(mine, malloryKey);
        _expectFailed("AA34 signature error", mine);
    }

    function testExpiredStampIsRefused() public {
        (, PackedUserOperation memory op) = _firstSwap();
        vm.warp(UNTIL + 1);
        _expectFailed("AA32 paymaster expired or not due", op);
    }

    function testStampRunsOnce() public {
        SwapAccount account = _existingAccount(alice);
        PackedUserOperation memory op = _op(address(account), 0, "", _swapBatch(10e18));
        _stamp(op, sponsor, backendKey);
        _userSigns(op, aliceKey);
        _send(op);
        uint256 left = ep.balanceOf(address(sponsor));
        _expectFailed("AA25 invalid account nonce", op);
        assertEq(ep.balanceOf(address(sponsor)), left);
        assertEq(ep.getNonce(address(account), 0), 1);
    }

    function testAnEmptyDepositRefuses() public {
        Window poor = new Window(backend);
        poor.deposit{value: 1000}();
        (, PackedUserOperation memory op) = _firstSwap();
        _stamp(op, poor, backendKey);
        _userSigns(op, aliceKey);
        _expectFailed("AA31 paymaster deposit too low", op);
    }

    /// Exactly the worst case must be in the deposit: one wei less and the operation is refused.
    function testTheDepositMustCoverTheWorstCase() public {
        Window pm = new Window(backend);
        pm.deposit{value: _worstCase(0) - 1}();
        (address account, PackedUserOperation memory op) = _firstSwap();
        _stamp(op, pm, backendKey);
        _userSigns(op, aliceKey);
        _expectFailed("AA31 paymaster deposit too low", op);
        pm.deposit{value: 1}();
        _send(op);
        assertEq(other.balanceOf(account), 50e18);
    }

    /// Alice's signature covers the stamp, so she cannot sign before the backend does.
    function testAliceCannotSignBeforeTheStamp() public {
        (, PackedUserOperation memory op) = _firstSwap();
        op.paymasterAndData = abi.encodePacked(address(sponsor), PM_VERIFY_GAS, uint128(0), uint48(0), UNTIL);
        _userSigns(op, aliceKey);
        bytes memory signedEarly = op.signature;
        _stamp(op, sponsor, backendKey);
        op.signature = signedEarly;
        _expectFailed("AA24 signature error", op);
    }

    /// A stamp for one paymaster does not work at another, even with the same backend key.
    function testStampNamesThePaymaster() public {
        Window second = new Window(backend);
        second.deposit{value: DEPOSIT}();
        (, PackedUserOperation memory op) = _firstSwap();
        bytes memory data = op.paymasterAndData;
        bytes20 swapped = bytes20(address(second));
        for (uint256 i; i < 20; i++) {
            data[i] = swapped[i];
        }
        op.paymasterAndData = data;
        _userSigns(op, aliceKey);
        _expectFailed("AA34 signature error", op);
    }

    /// A stamp made on one chain does not work on another, though Alice signs again there.
    function testStampNamesTheChain() public {
        (, PackedUserOperation memory op) = _firstSwap();
        vm.chainId(block.chainid + 1);
        _userSigns(op, aliceKey);
        _expectFailed("AA34 signature error", op);
    }

    /// The swap asks for more than Alice holds: it reverts, and the sponsor still pays.
    function testARevertedSwapStillCostsTheSponsor() public {
        address account = factory.getAddress(alice);
        usd.mint(account, 50e18);
        PackedUserOperation memory op = _op(account, 0, _init(alice), _swapBatch(80e18));
        _stamp(op, sponsor, backendKey);
        _userSigns(op, aliceKey);
        uint256 before = ep.balanceOf(address(sponsor));
        vm.recordLogs();
        _send(op);
        OpResult memory r = _receipt();
        assertFalse(r.success);
        assertEq(usd.balanceOf(account), 50e18);
        assertEq(before - ep.balanceOf(address(sponsor)), r.cost);
        assertGt(r.cost, 0);
        console.log("revert.cost_wei", r.cost);
        console.log("revert.asked_tokens", uint256(80));
        console.log("revert.holds_tokens", usd.balanceOf(account) / 1e18);
    }

    /// Fresh keys are free. Each new account is built and paid for, and Mallory spends nothing.
    function testFreshAccountsCostTheirMakerNothing() public {
        uint256 total;
        uint256 first;
        for (uint256 i; i < 3; i++) {
            (address owner, uint256 key) = makeAddrAndKey(string(abi.encodePacked("fake", vm.toString(i))));
            address account = factory.getAddress(owner);
            PackedUserOperation memory op = _op(account, 0, _init(owner), _batch(address(usd), abi.encodeCall(IERC20.approve, (address(swapper), 1))));
            _stamp(op, sponsor, backendKey);
            _userSigns(op, key);
            vm.recordLogs();
            _send(op);
            OpResult memory r = _receipt();
            assertTrue(r.success);
            assertEq(owner.balance + account.balance, 0);
            total += r.cost;
            if (i == 0) first = r.cost;
        }
        assertEq(DEPOSIT - ep.balanceOf(address(sponsor)), total);
        console.log("fake.count", uint256(3));
        console.log("fake.cost_wei", first);
        console.log("fake.total_wei", total);
    }

    // ---------- paying in tokens ----------
    function _existingAccount(address owner) internal returns (SwapAccount account) {
        account = SwapAccount(payable(factory.getAddress(owner)));
        vm.prank(address(ep.senderCreator()));
        factory.createAccount(owner);
        usd.mint(address(account), 100e18);
    }

    function _tokenOp(address account, address pm, bytes memory callData, uint256 key)
        internal
        view
        returns (PackedUserOperation memory op)
    {
        op = _op(account, ep.getNonce(account, 0), "", callData);
        op.paymasterAndData = abi.encodePacked(pm, PM_VERIFY_GAS, PM_POSTOP_GAS);
        _userSigns(op, key);
    }

    function testTokenPaymasterChargesThenRefunds() public {
        TokenPaymaster pm = new TokenPaymaster(usd);
        pm.deposit{value: DEPOSIT}();
        SwapAccount account = _existingAccount(alice);
        vm.prank(address(account));
        usd.approve(address(pm), type(uint256).max);

        uint256 maxCost = _worstCase(PM_POSTOP_GAS);
        PackedUserOperation memory op = _tokenOp(address(account), address(pm), _swapBatch(50e18), aliceKey);
        vm.recordLogs();
        _send(op);
        Vm.Log[] memory logs = vm.getRecordedLogs();

        uint256 charged = usd.balanceOf(address(pm));
        assertEq(usd.balanceOf(address(account)), 50e18 - charged);
        assertEq(other.balanceOf(address(account)), 50e18);
        assertEq(address(account).balance, 0);

        // the first transfer into the paymaster is the worst case, taken before the call
        uint256 taken;
        uint256 back;
        uint256 cost;
        for (uint256 i; i < logs.length; i++) {
            if (logs[i].emitter == address(usd) && logs[i].topics[0] == IERC20.Transfer.selector) {
                address from = address(uint160(uint256(logs[i].topics[1])));
                address to = address(uint160(uint256(logs[i].topics[2])));
                uint256 amount = abi.decode(logs[i].data, (uint256));
                if (to == address(pm)) taken = amount;
                if (from == address(pm)) back = amount;
            }
            if (logs[i].topics[0] == IEntryPoint.UserOperationEvent.selector) {
                (,, cost,) = abi.decode(logs[i].data, (uint256, bool, uint256, uint256));
            }
        }
        assertEq(taken - back, charged);
        assertGe(taken, maxCost * pm.TOKENS_PER_ETHER() / 1e18);
        assertGe(charged, cost * pm.TOKENS_PER_ETHER() / 1e18);
        assertLt(charged, taken);
        assertEq(DEPOSIT - ep.balanceOf(address(pm)), cost);
        console.log("token.rate_per_ether", pm.TOKENS_PER_ETHER() / 1e18);
        console.log("token.taken", taken);
        console.log("token.back", back);
        console.log("token.charged", charged);
        console.log("token.cost_wei", cost);
    }

    /// Mallory's call sends the tokens elsewhere, so a charge after the call finds nothing.
    function testChargingAfterTheCallCanFail() public {
        PostPayPaymaster pm = new PostPayPaymaster(usd);
        pm.deposit{value: DEPOSIT}();
        SwapAccount account = _existingAccount(mallory);
        vm.prank(address(account));
        usd.approve(address(pm), type(uint256).max);

        bytes memory drain = _batch(address(usd), abi.encodeCall(IERC20.transfer, (mallory, 100e18)));
        PackedUserOperation memory op = _tokenOp(address(account), address(pm), drain, malloryKey);
        vm.recordLogs();
        _send(op); // the bundle succeeds
        OpResult memory r = _receipt();

        assertFalse(r.success);
        assertEq(usd.balanceOf(address(pm)), 0); // nothing collected
        assertEq(usd.balanceOf(address(account)), 100e18); // the call was undone
        assertEq(usd.balanceOf(mallory), 0);
        assertEq(DEPOSIT - ep.balanceOf(address(pm)), r.cost);
        assertGt(r.cost, 0);
        console.log("postpay.cost_wei", r.cost);
        console.log("postpay.got_tokens", uint256(0));
        console.log("postpay.holds_tokens", usd.balanceOf(address(account)) / 1e18);
    }

    /// The same trick against the worst-case-first paymaster: it keeps the fee.
    function testChargingFirstHoldsAgainstTheSameTrick() public {
        TokenPaymaster pm = new TokenPaymaster(usd);
        pm.deposit{value: DEPOSIT}();
        SwapAccount account = _existingAccount(mallory);
        vm.prank(address(account));
        usd.approve(address(pm), type(uint256).max);

        bytes memory drain = _batch(address(usd), abi.encodeCall(IERC20.transfer, (mallory, 100e18)));
        PackedUserOperation memory op = _tokenOp(address(account), address(pm), drain, malloryKey);
        vm.recordLogs();
        _send(op);
        OpResult memory r = _receipt();

        assertFalse(r.success);
        uint256 got = usd.balanceOf(address(pm));
        assertGe(got, r.cost * pm.TOKENS_PER_ETHER() / 1e18);
        assertEq(usd.balanceOf(address(account)), 100e18 - got);
        console.log("prepay.got", got);
    }

    /// Only the EntryPoint may ask the paymaster to commit money.
    function testOnlyTheEntryPointMayAskToPay() public {
        (, PackedUserOperation memory op) = _firstSwap();
        vm.expectRevert(abi.encodeWithSignature("PaymasterUnauthorized(address)", address(this)));
        sponsor.validatePaymasterUserOp(op, bytes32(0), 1);
    }
}
