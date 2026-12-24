// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console, Vm} from "forge-std/Test.sol";
import {EntryPoint} from "account-abstraction/core/EntryPoint.sol";
import {IEntryPoint} from "account-abstraction/interfaces/IEntryPoint.sol";
import {PackedUserOperation as EpUserOp} from "account-abstraction/interfaces/PackedUserOperation.sol";
import {PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {
    IERC7579Execution,
    IERC7579ModuleConfig,
    Execution
} from "@openzeppelin/contracts/interfaces/draft-IERC7579.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SessionAccount} from "../src/SessionAccount.sol";
import {SessionKeyValidator} from "../src/SessionKeyValidator.sol";
import {LooseValidator} from "../src/LooseValidator.sol";
import {ToyUSDC, ToyExchange} from "../src/Toys.sol";

contract SessionKeysTest is Test {
    EntryPoint ep = EntryPoint(payable(address(ERC4337Utils.ENTRYPOINT_V08)));
    ToyUSDC usdc;
    ToyExchange exchange;
    SessionKeyValidator validator;
    SessionAccount account;

    address alice;
    uint256 aliceKey;
    address bot;
    uint256 botKey;
    address mallory;
    address payable bundler = payable(makeAddr("bundler"));

    uint128 constant VERIFY_GAS = 500_000;
    uint128 constant CALL_GAS = 150_000;
    uint256 constant PRE_GAS = 50_000;
    uint128 constant TIP = 1 gwei;
    uint128 constant MAX_FEE = 20 gwei;

    uint256 constant DOLLAR = 1e6;
    uint256 constant CAP = 100 * DOLLAR;
    uint256 constant FEE_BUDGET = 0.5 ether;
    uint256 constant START = 1_800_000_000;

    function setUp() public {
        deployCodeTo("EntryPoint.sol:EntryPoint", "", address(ep));
        (alice, aliceKey) = makeAddrAndKey("alice");
        (bot, botKey) = makeAddrAndKey("trading bot");
        mallory = makeAddr("mallory");
        usdc = new ToyUSDC();
        exchange = new ToyExchange(usdc);
        validator = new SessionKeyValidator();
        account = _newAccount(validator);
        vm.fee(10 gwei);
        vm.warp(START);
    }

    // ---------- helpers ----------
    function _newAccount(SessionKeyValidator v) internal returns (SessionAccount a) {
        a = new SessionAccount(alice, address(v));
        vm.deal(address(a), 1 ether);
        usdc.mint(address(a), 1_000 * DOLLAR);
        vm.prank(address(a)); // Alice's one-time approval for the exchange
        usdc.approve(address(exchange), type(uint256).max);
    }

    function _single(address target, uint256 value, bytes memory data) internal pure returns (bytes memory) {
        return abi.encodeCall(IERC7579Execution.execute, (bytes32(0), abi.encodePacked(target, value, data)));
    }

    function _trade(uint256 amount) internal view returns (bytes memory) {
        return _single(address(exchange), 0, abi.encodeCall(ToyExchange.trade, (amount)));
    }

    function _op(SessionAccount a, uint192 lane, bytes memory callData) internal view returns (PackedUserOperation memory op) {
        op.sender = address(a);
        op.nonce = ep.getNonce(address(a), lane);
        op.callData = callData;
        op.accountGasLimits = bytes32((uint256(VERIFY_GAS) << 128) | CALL_GAS);
        op.preVerificationGas = PRE_GAS;
        op.gasFees = bytes32((uint256(TIP) << 128) | MAX_FEE);
    }

    function _sign(PackedUserOperation memory op, uint256 key) internal view returns (PackedUserOperation memory) {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, ep.getUserOpHash(_abi(op)));
        op.signature = abi.encodePacked(r, s, v);
        return op;
    }

    function _abi(PackedUserOperation memory op) internal pure returns (EpUserOp memory) {
        return abi.decode(abi.encode(op), (EpUserOp));
    }

    /// The nonce key of a session operation: the module, then the day.
    function _lane(SessionKeyValidator v, uint32 day) internal pure returns (uint192) {
        return uint192((uint256(uint160(address(v))) << 32) | day);
    }

    function _botOp(uint32 day, bytes memory callData) internal view returns (PackedUserOperation memory) {
        return _sign(_op(account, _lane(validator, day), callData), botKey);
    }

    function _one(PackedUserOperation memory op) internal pure returns (PackedUserOperation[] memory ops) {
        ops = new PackedUserOperation[](1);
        ops[0] = op;
    }

    function _send(PackedUserOperation[] memory ops, address payable beneficiary) internal {
        EpUserOp[] memory list = new EpUserOp[](ops.length);
        for (uint256 i; i < ops.length; i++) {
            list[i] = _abi(ops[i]);
        }
        vm.prank(beneficiary, beneficiary);
        ep.handleOps(list, beneficiary);
    }

    function _run(PackedUserOperation memory op) internal {
        _send(_one(op), bundler);
    }

    function _refused(PackedUserOperation memory op, bytes4 why) internal {
        vm.expectRevert(
            abi.encodeWithSelector(IEntryPoint.FailedOpWithRevert.selector, 0, "AA23 reverted", abi.encodeWithSelector(why))
        );
        this.run(op);
    }

    function _refusedByEntryPoint(PackedUserOperation memory op, string memory code) internal {
        vm.expectRevert(abi.encodeWithSelector(IEntryPoint.FailedOp.selector, 0, code));
        this.run(op);
    }

    function run(PackedUserOperation memory op) external {
        _run(op);
    }

    /// Alice grants with her own key, through an ordinary operation.
    function _grant(SessionKeyValidator v, SessionAccount a, uint256 feeBudget) internal {
        bytes memory data =
            abi.encodeCall(v.grant, (bot, address(exchange), ToyExchange.trade.selector, CAP, feeBudget, 7));
        _run(_sign(_op(a, 0, _single(address(v), 0, data)), aliceKey));
        vm.warp(block.timestamp + 1);
    }

    // ---------- the rules ----------
    function testAllowedCallsAndTheDailyCap() public {
        _grant(validator, account, FEE_BUDGET);
        _run(_botOp(0, _trade(60 * DOLLAR)));
        _run(_botOp(0, _trade(40 * DOLLAR)));
        _refused(_botOp(0, _trade(1 * DOLLAR)), SessionKeyValidator.OverDayCap.selector);
        assertEq(exchange.traded(address(account)), CAP);
        assertEq(validator.spent(bot, address(account), 0), CAP);
        console.log("cap.first", uint256(60));
        console.log("cap.second", uint256(40));
        console.log("cap.day", CAP / DOLLAR);
    }

    function testOnlyThatContractAndFunction() public {
        _grant(validator, account, FEE_BUDGET);
        bytes4 no = SessionKeyValidator.NotAllowed.selector;
        // a transfer or an approval on the token
        _refused(_botOp(0, _single(address(usdc), 0, abi.encodeCall(IERC20.transfer, (mallory, 1 * DOLLAR)))), no);
        _refused(_botOp(0, _single(address(usdc), 0, abi.encodeCall(IERC20.approve, (mallory, 1 * DOLLAR)))), no);
        // another function on the exchange, ether sent along, too much data
        _refused(_botOp(0, _single(address(exchange), 0, abi.encodeCall(IERC20.approve, (mallory, 1)))), no);
        _refused(_botOp(0, _single(address(exchange), 1, abi.encodeCall(ToyExchange.trade, (1)))), no);
        _refused(_botOp(0, abi.encodePacked(_trade(1), bytes32(0))), no);
        // the account itself: a new key, a new module, or the module removed
        bytes memory more = abi.encodeCall(validator.grant, (bot, address(usdc), IERC20.transfer.selector, 1, 1, 7));
        _refused(_botOp(0, _single(address(validator), 0, more)), no);
        _refused(_botOp(0, _single(address(0), 0, abi.encodeCall(ToyExchange.trade, (1)))), no);
        _refused(_botOp(0, abi.encodeCall(IERC7579ModuleConfig.installModule, (1, mallory, ""))), no);
        _refused(_botOp(0, abi.encodeCall(IERC7579ModuleConfig.uninstallModule, (1, address(validator), ""))), no);
        // batches and delegate calls
        Execution[] memory list = new Execution[](1);
        list[0] = Execution(address(exchange), 0, abi.encodeCall(ToyExchange.trade, (1)));
        _refused(_botOp(0, abi.encodeCall(IERC7579Execution.execute, (bytes32(bytes1(0x01)), abi.encode(list)))), no);
        _refused(
            _botOp(
                0,
                abi.encodeCall(
                    IERC7579Execution.execute,
                    (bytes32(bytes1(0xff)), abi.encodePacked(address(exchange), abi.encodeCall(ToyExchange.trade, (1))))
                )
            ),
            no
        );
        assertEq(exchange.traded(address(account)), 0);
        assertEq(usdc.balanceOf(address(account)), 1_000 * DOLLAR);
    }

    function testNoSignedMessagesAndNoOwnerPath() public {
        _grant(validator, account, FEE_BUDGET);
        bytes32 hash = keccak256("a permit that would move money");
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(botKey, hash);
        bytes memory sig = abi.encodePacked(address(validator), r, s, v);
        assertEq(account.isValidSignature(hash, sig), bytes4(0xffffffff));
        // without the module in the nonce key, the account checks Alice's key
        _refusedByEntryPoint(_sign(_op(account, 0, _trade(1)), botKey), "AA24 signature error");
    }

    // ---------- time ----------
    function testExpiryAndTheDayWindow() public {
        _grant(validator, account, FEE_BUDGET);
        // today's operation cannot claim tomorrow
        _refusedByEntryPoint(_botOp(1, _trade(1)), "AA22 expired or not due");
        vm.warp(START + 6 days + 12 hours);
        _run(_botOp(6, _trade(1 * DOLLAR)));
        vm.warp(START + 7 days + 1);
        _refusedByEntryPoint(_botOp(6, _trade(1)), "AA22 expired or not due");
        _refused(_botOp(7, _trade(1)), SessionKeyValidator.NotAllowed.selector);
        console.log("expiry.days", uint256(7));
    }

    function testTwoCapsAroundTheEndOfADay() public {
        _grant(validator, account, FEE_BUDGET);
        vm.warp(START + 1 days - 60);
        _run(_botOp(0, _trade(CAP)));
        vm.warp(START + 1 days + 60);
        _run(_botOp(1, _trade(CAP)));
        assertEq(exchange.traded(address(account)), 2 * CAP);
        console.log("seam.total", 2 * CAP / DOLLAR);
        console.log("seam.seconds_apart", uint256(120));
    }

    function testTheWorstWeek() public {
        _grant(validator, account, FEE_BUDGET);
        for (uint32 d; d < 7; d++) {
            vm.warp(START + d * 1 days + 2);
            _run(_botOp(d, _trade(CAP)));
        }
        assertEq(exchange.traded(address(account)), 7 * CAP);
        console.log("week.total", 7 * CAP / DOLLAR);
    }

    // ---------- the walk ----------
    function testBreachThenRevoke() public {
        _grant(validator, account, FEE_BUDGET);
        // Mallory has the bot's key.
        _refused(
            _botOp(0, _single(address(usdc), 0, abi.encodeCall(IERC20.transfer, (mallory, 1_000 * DOLLAR)))),
            SessionKeyValidator.NotAllowed.selector
        );
        _refused(_botOp(0, _trade(1_000 * DOLLAR)), SessionKeyValidator.OverDayCap.selector);
        _run(_botOp(0, _trade(CAP)));
        _refused(_botOp(0, _trade(1)), SessionKeyValidator.OverDayCap.selector);
        // Alice revokes, with her own key.
        _run(_sign(_op(account, 0, _single(address(validator), 0, abi.encodeCall(validator.revoke, (bot)))), aliceKey));
        vm.warp(START + 1 days + 60);
        _refusedByEntryPoint(_botOp(1, _trade(1)), "AA24 signature error");
        assertEq(usdc.balanceOf(mallory), 0);
        assertEq(usdc.balanceOf(address(account)), 1_000 * DOLLAR - CAP);
        console.log("breach.ask", uint256(1_000));
        console.log("breach.got_through", CAP / DOLLAR);
        console.log("breach.left", usdc.balanceOf(address(account)) / DOLLAR);
    }

    /// A trade that fails when it runs has still used its room for the day.
    function testAFailedTradeStillUsesTheRoom() public {
        _grant(validator, account, FEE_BUDGET);
        vm.prank(address(account));
        usdc.approve(address(exchange), 0);
        _run(_botOp(0, _trade(CAP)));
        assertEq(exchange.traded(address(account)), 0);
        assertEq(validator.spent(bot, address(account), 0), CAP);
    }

    // ---------- the traps ----------
    function _twoHundreds(SessionKeyValidator v, SessionAccount a) internal view returns (PackedUserOperation[] memory ops) {
        ops = new PackedUserOperation[](2);
        ops[0] = _sign(_op(a, _lane(v, 0), _trade(CAP)), botKey);
        PackedUserOperation memory second = _op(a, _lane(v, 0), _trade(CAP));
        second.nonce += 1;
        ops[1] = _sign(second, botKey);
    }

    function testCountingLaterLetsTwoThrough() public {
        LooseValidator loose = new LooseValidator();
        SessionAccount a = _newAccount(loose);
        _grant(loose, a, FEE_BUDGET);
        _send(_twoHundreds(loose, a), bundler);
        assertEq(exchange.traded(address(a)), 2 * CAP);
        console.log("loose.ops", uint256(2));
        console.log("loose.total", exchange.traded(address(a)) / DOLLAR);
    }

    function testCountingAtTheCheckStopsTheSecond() public {
        _grant(validator, account, FEE_BUDGET);
        PackedUserOperation[] memory ops = _twoHundreds(validator, account);
        vm.expectRevert(
            abi.encodeWithSelector(
                IEntryPoint.FailedOpWithRevert.selector,
                1,
                "AA23 reverted",
                abi.encodeWithSelector(SessionKeyValidator.OverDayCap.selector)
            )
        );
        this.send(ops);
        _run(ops[0]); // the first one alone is fine
        assertEq(exchange.traded(address(account)), CAP);
    }

    function send(PackedUserOperation[] memory ops) external {
        _send(ops, bundler);
    }

    /// Mallory's own bundle: a tiny trade, a huge fee, and Mallory collects it.
    function _greedy() internal view returns (PackedUserOperation memory op) {
        op = _op(account, _lane(validator, 0), _trade(1 * DOLLAR));
        op.preVerificationGas = 1_000_000;
        op.gasFees = bytes32((uint256(500 gwei) << 128) | uint256(500 gwei));
        op = _sign(op, botKey);
    }

    function testFeesAreSpendingToo() public {
        _grant(validator, account, type(uint256).max); // a rule card that says nothing about fees
        uint256 before = address(account).balance + ep.balanceOf(address(account));
        _send(_one(_greedy()), payable(mallory));
        uint256 lost = before - address(account).balance - ep.balanceOf(address(account));
        assertGt(lost, 0.5 ether);
        assertEq(mallory.balance, lost);
        assertEq(exchange.traded(address(account)), 1 * DOLLAR);
        console.log("fee.lost_wei", lost);
        console.log("fee.start_wei", uint256(1 ether));
        console.log("fee.trade", uint256(1));
    }

    function testAFeeBudgetStopsIt() public {
        _grant(validator, account, 0.05 ether);
        _refused(_greedy(), SessionKeyValidator.OverFeeBudget.selector);
        _run(_botOp(0, _trade(1 * DOLLAR))); // an ordinary fee fits
        console.log("fee.budget_wei", uint256(0.05 ether));
    }
}
