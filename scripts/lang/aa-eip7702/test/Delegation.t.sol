// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {VmSafe} from "forge-std/Vm.sol";
import {EIP7702Utils} from "@openzeppelin/contracts/account/utils/EIP7702Utils.sol";
import {ERC7579Utils} from "@openzeppelin/contracts/account/utils/draft-ERC7579Utils.sol";
import {Execution} from "@openzeppelin/contracts/interfaces/draft-IERC7579.sol";
import {RLP} from "@openzeppelin/contracts/utils/RLP.sol";
import {SignatureChecker} from "@openzeppelin/contracts/utils/cryptography/SignatureChecker.sol";
import {WalletCode, WalletCodeThatSigns} from "../src/WalletCode.sol";
import {LimitCode, TrustCode} from "../src/Rules.sol";
import {OpenSetup, SignedSetup} from "../src/Setup.sol";
import {Drainer} from "../src/Drainer.sol";
import {Coin, Shop} from "../src/Shop.sol";

// Forge applies EIP-7702 delegations through cheatcodes. Protocol steps it does not model the way a node does
// (the nonce bump, skipping a stale tuple) are not asserted here: they come from the EIP's text.
contract DelegationTest is Test {
    using RLP for RLP.Encoder;

    // Batch of calls, revert everything if one fails (ERC-7821).
    bytes32 constant BATCH = bytes32(bytes1(0x01));

    address alice;
    uint256 aliceKey;
    address payable bob = payable(makeAddr("bob"));
    address payable mallory = payable(makeAddr("mallory"));

    function setUp() public {
        (alice, aliceKey) = makeAddrAndKey("alice");
        vm.deal(alice, 10 ether);
    }

    function _pointerTo(address code) internal pure returns (bytes memory) {
        return abi.encodePacked(bytes3(0xef0100), code);
    }

    /// What the key signs: keccak256(0x05 || rlp([chain_id, address, nonce])).
    function _message(uint256 chainId, address code, uint256 nonce) internal pure returns (bytes32) {
        bytes memory list = RLP.encoder().push(chainId).push(code).push(nonce).encode();
        return keccak256(abi.encodePacked(uint8(0x05), list));
    }

    // ---------- the pointer ----------
    function test_delegating_writes_a_23_byte_pointer() public {
        address wallet = address(new WalletCode());
        assertEq(alice.code.length, 0);

        VmSafe.SignedDelegation memory signed = vm.signDelegation(wallet, aliceKey);
        // the signature covers exactly chain id, contract and nonce
        assertEq(ecrecover(_message(block.chainid, wallet, signed.nonce), signed.v + 27, signed.r, signed.s), alice);

        vm.prank(mallory); // anyone may carry the signed authorization and pay the gas
        vm.attachDelegation(signed);
        (bool ok,) = alice.call("");
        assertTrue(ok);

        assertEq(alice.code, _pointerTo(wallet));
        assertEq(alice.code.length, 23);
        assertEq(EIP7702Utils.fetchDelegate(alice), wallet);
        assertEq(alice.balance, 10 ether); // same address, same money
        console.log("pointer.bytes", alice.code.length);
        console.log("addr.alice", alice);
        console.log("addr.code", wallet);
    }

    function test_borrowed_code_writes_her_storage() public {
        LimitCode shared = new LimitCode();
        vm.signAndAttachDelegation(address(shared), aliceKey);
        vm.prank(alice);
        LimitCode(payable(alice)).setLimit(1 ether);

        assertEq(LimitCode(payable(alice)).limit(), 1 ether);
        assertEq(uint256(vm.load(alice, 0)), 1 ether);
        assertEq(shared.limit(), 0); // the shared contract's own storage is untouched
        console.log("storage.hers_wei", LimitCode(payable(alice)).limit());
        console.log("storage.shared_wei", shared.limit());
    }

    // ---------- batching ----------
    function _batch(Coin coin, Shop shop, uint256 approveAmount, uint256 swapAmount)
        internal
        pure
        returns (bytes memory)
    {
        Execution[] memory calls = new Execution[](2);
        calls[0] = Execution(address(coin), 0, abi.encodeCall(coin.approve, (address(shop), approveAmount)));
        calls[1] = Execution(address(shop), 0, abi.encodeCall(shop.swap, (swapAmount)));
        return ERC7579Utils.encodeBatch(calls);
    }

    function test_approve_and_swap_in_one_transaction() public {
        WalletCode wallet = new WalletCode();
        Coin coin = new Coin();
        Shop shop = new Shop(coin);
        coin.mint(alice, 100);

        vm.signAndAttachDelegation(address(wallet), aliceKey);
        vm.prank(alice); // Alice sends it herself, to her own address
        WalletCode(payable(alice)).execute(BATCH, _batch(coin, shop, 100, 100));

        assertEq(coin.balanceOf(alice), 0);
        assertEq(shop.tickets(alice), 100); // the shop saw Alice's address as the caller
        console.log("batch.tickets", shop.tickets(alice));
    }

    function test_one_failed_call_undoes_the_batch_but_not_the_pointer() public {
        WalletCode wallet = new WalletCode();
        Coin coin = new Coin();
        Shop shop = new Shop(coin);
        coin.mint(alice, 100);
        uint256 approved = 100;
        uint256 asked = 101; // she only has 100
        bytes memory data = _batch(coin, shop, approved, asked);

        vm.signAndAttachDelegation(address(wallet), aliceKey);
        vm.prank(alice);
        (bool ok,) = alice.call(abi.encodeWithSignature("execute(bytes32,bytes)", BATCH, data));

        assertFalse(ok);
        assertEq(coin.allowance(alice, address(shop)), 0); // the approval was undone with the swap
        assertEq(coin.balanceOf(alice), 100);
        assertEq(alice.code, _pointerTo(address(wallet))); // the delegation stayed
        console.log("batch.approved", approved);
        console.log("batch.too_much", asked);
    }

    function test_a_stranger_cannot_run_a_batch() public {
        WalletCode wallet = new WalletCode();
        vm.signAndAttachDelegation(address(wallet), aliceKey);
        Execution[] memory calls = new Execution[](1);
        calls[0] = Execution(mallory, 1 ether, "");
        vm.prank(mallory);
        vm.expectRevert();
        WalletCode(payable(alice)).execute(BATCH, ERC7579Utils.encodeBatch(calls));
        assertEq(alice.balance, 10 ether);
    }

    // ---------- the old key ----------
    function test_the_old_key_ignores_the_codes_rules() public {
        LimitCode shared = new LimitCode();
        vm.signAndAttachDelegation(address(shared), aliceKey);
        vm.prank(alice);
        LimitCode(payable(alice)).setLimit(1 ether);

        vm.prank(alice);
        vm.expectRevert("over the limit");
        LimitCode(payable(alice)).pay(bob, 5 ether);

        vm.prank(alice); // a plain transfer signed by the key never runs the code
        (bool ok,) = bob.call{value: 5 ether}("");
        assertTrue(ok);
        assertEq(bob.balance, 5 ether);
        console.log("key.limit_wei", uint256(1 ether));
        console.log("key.sent_wei", bob.balance);
    }

    function test_the_key_can_clear_the_pointer_and_storage_stays() public {
        LimitCode shared = new LimitCode();
        vm.signAndAttachDelegation(address(shared), aliceKey);
        vm.prank(alice);
        LimitCode(payable(alice)).setLimit(1 ether);

        vm.signAndAttachDelegation(address(0), aliceKey);
        (bool ok,) = alice.call("");
        assertTrue(ok);
        assertEq(alice.code.length, 0); // a plain account again
        assertEq(uint256(vm.load(alice, 0)), 1 ether); // but the old value is still there
    }

    // ---------- traps ----------
    function test_a_malicious_delegate_takes_everything() public {
        Drainer bad = new Drainer(mallory);
        VmSafe.SignedDelegation memory tricked = vm.signDelegation(address(bad), aliceKey);

        vm.startPrank(mallory); // Alice sends nothing and pays no gas
        vm.attachDelegation(tricked);
        Drainer(alice).sweep();
        vm.stopPrank();

        assertEq(alice.balance, 0);
        assertEq(mallory.balance, 10 ether);
        console.log("drain.taken_wei", mallory.balance);
    }

    // One authorization with chain id 0, signed when Alice's count was 5, carried to three chains.
    // One test per chain: each starts from fresh state, like a separate chain.
    function _carryTo(uint256 chainId, uint64 countThere) internal returns (bool) {
        address wallet = address(new WalletCode());
        VmSafe.SignedDelegation memory anywhere = _signFor(0, wallet, 5);
        assertEq(ecrecover(_message(0, wallet, 5), anywhere.v + 27, anywhere.r, anywhere.s), alice);
        vm.chainId(chainId);
        vm.setNonce(alice, countThere);
        bool ok = this.tryAttach(anywhere, true);
        assertEq(EIP7702Utils.fetchDelegate(alice), ok ? wallet : address(0));
        return ok;
    }

    function test_chain_zero_applies_on_chain_a() public {
        uint64 count = 5;
        assertTrue(_carryTo(1, count));
        console.log("chain.a_applied_count", count);
    }

    function test_chain_zero_applies_on_chain_b() public {
        uint64 count = 5;
        assertTrue(_carryTo(8453, count));
        console.log("chain.b_applied_count", count);
    }

    function test_chain_zero_needs_a_matching_count() public {
        uint64 count = 2;
        assertFalse(_carryTo(42161, count));
        console.log("chain.c_refused_count", count);
    }

    function test_a_chain_bound_authorization_stays_home() public {
        address wallet = address(new WalletCode());
        vm.chainId(1);
        VmSafe.SignedDelegation memory home = _signFor(1, wallet, 0);
        vm.chainId(8453);
        this.tryAttach(home, false);
        assertEq(EIP7702Utils.fetchDelegate(alice), address(0));
        vm.chainId(1);
        assertTrue(this.tryAttach(home, false));
        assertEq(EIP7702Utils.fetchDelegate(alice), wallet);
    }

    function _signFor(uint256 chainId, address code, uint256 nonce)
        internal
        view
        returns (VmSafe.SignedDelegation memory d)
    {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(aliceKey, _message(chainId, code, nonce));
        d = VmSafe.SignedDelegation({v: v - 27, r: r, s: s, nonce: uint64(nonce), implementation: code});
    }

    function tryAttach(VmSafe.SignedDelegation memory d, bool anyChain) external returns (bool) {
        try vm.attachDelegation(d, anyChain) {} catch {
            return false;
        }
        (bool ok,) = alice.call("");
        return ok && alice.code.length == 23;
    }

    // ---------- setup ----------
    function test_open_setup_is_taken_by_whoever_is_first() public {
        OpenSetup shared = new OpenSetup();
        address appKey = makeAddr("app");
        VmSafe.SignedDelegation memory fromAlice = vm.signDelegation(address(shared), aliceKey);

        // The app is about to send this authorization and the setup call, paying the gas. Mallory sees that pending
        // transaction, copies the authorization into another one, and goes first. (Had Alice sent it herself, the
        // authorization would carry her nonce plus one, and a copy sent first would not apply.)
        vm.startPrank(mallory);
        vm.attachDelegation(fromAlice);
        OpenSetup(payable(alice)).initialize(mallory);
        vm.stopPrank();

        // the app's transaction arrives second: the pointer is already there, and setup is taken
        vm.expectRevert("already set");
        OpenSetup(payable(alice)).initialize(appKey);

        vm.prank(mallory);
        OpenSetup(payable(alice)).pay(mallory, 10 ether);
        assertEq(mallory.balance, 10 ether);
        console.log("open.taken_wei", mallory.balance);
    }

    function test_signed_setup_refuses_a_stranger() public {
        SignedSetup shared = new SignedSetup();
        address appKey = makeAddr("app");
        VmSafe.SignedDelegation memory fromAlice = vm.signDelegation(address(shared), aliceKey);
        (uint8 v, bytes32 r, bytes32 s) =
            vm.sign(aliceKey, keccak256(abi.encode("setup", block.chainid, alice, appKey)));
        bytes memory herChoice = abi.encodePacked(r, s, v);

        vm.startPrank(mallory);
        vm.attachDelegation(fromAlice);
        vm.expectRevert("not the account");
        SignedSetup(payable(alice)).initialize(mallory, herChoice); // her signature does not name Mallory
        // the most Mallory can do is deliver what Alice signed
        SignedSetup(payable(alice)).initialize(appKey, herChoice);
        vm.expectRevert("not trusted");
        SignedSetup(payable(alice)).pay(mallory, 1 ether);
        vm.stopPrank();

        assertEq(SignedSetup(payable(alice)).trusted(), appKey);
        assertEq(alice.balance, 10 ether);
    }

    // ---------- switching code ----------
    function test_new_code_reads_old_storage_as_something_else() public {
        LimitCode first = new LimitCode();
        TrustCode second = new TrustCode();
        vm.signAndAttachDelegation(address(first), aliceKey);
        vm.prank(alice);
        LimitCode(payable(alice)).setLimit(1 ether);

        vm.signAndAttachDelegation(address(second), aliceKey);
        address seen = TrustCode(payable(alice)).trusted();
        assertEq(seen, address(uint160(1 ether)));
        console.log("switch.seen_as", seen);
    }

    // ---------- now the account has code ----------
    function test_an_app_that_checks_for_code_now_asks_the_code() public {
        bytes32 hash = keccak256("Sign in to the exchange");
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(aliceKey, hash);
        bytes memory sig = abi.encodePacked(r, s, v);
        assertTrue(SignatureChecker.isValidSignatureNow(alice, hash, sig)); // plain account: recover

        WalletCode quiet = new WalletCode();
        vm.signAndAttachDelegation(address(quiet), aliceKey);
        (bool ok,) = alice.call("");
        assertTrue(ok);
        assertFalse(SignatureChecker.isValidSignatureNow(alice, hash, sig)); // same key, same signature

        WalletCodeThatSigns answers = new WalletCodeThatSigns();
        vm.signAndAttachDelegation(address(answers), aliceKey);
        (ok,) = alice.call("");
        assertTrue(ok);
        assertTrue(SignatureChecker.isValidSignatureNow(alice, hash, sig));
    }
}
