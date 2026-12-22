// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import {MessageHashUtils} from "@openzeppelin/contracts/utils/cryptography/MessageHashUtils.sol";
import {ERC20Permit} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Permit.sol";
import {NaiveVault} from "../src/NaiveVault.sol";
import {SafeVault} from "../src/SafeVault.sol";
import {Checker} from "../src/Checker.sol";
import {Gate} from "../src/Gate.sol";
import {TwinVault} from "../src/TwinVault.sol";
import {PermitToken} from "../src/PermitToken.sol";

contract SignaturesTest is Test {
    // The order of the secp256k1 curve.
    uint256 constant N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141;

    address alice;
    uint256 aliceKey;
    address bob = makeAddr("bob");
    address relayer = makeAddr("relayer");

    function setUp() public {
        (alice, aliceKey) = makeAddrAndKey("alice");
        vm.deal(address(this), 100 ether);
    }

    // ---------- recover ----------

    function testRecoverNamesTheSigner() public {
        bytes memory message = "pay Bob 1 ether";
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(aliceKey, keccak256(message));
        Checker c = new Checker(alice);
        assertEq(c.check(message, v, r, s), alice);

        address who = ecrecover(keccak256("pay Bob 9 ether"), v, r, s);
        assertTrue(who != alice && who != address(0));
        vm.expectRevert(bytes("bad sig"));
        c.check("pay Bob 9 ether", v, r, s);

        console.log("signer     ", alice);
        console.log("1 ether -> ", ecrecover(keccak256(message), v, r, s));
        console.log("9 ether -> ", who);
        console.log("hash1", vm.toString(keccak256(message)));
        console.log("hash9", vm.toString(keccak256("pay Bob 9 ether")));
        console.log("v", v);
        console.log("r", vm.toString(r));
        console.log("s", vm.toString(s));
    }

    function testBrokenSignatureGivesZero() public {
        // v must be 27 or 28; this one is junk.
        address who = ecrecover(keccak256("anything"), 0, bytes32(uint256(1)), bytes32(uint256(2)));
        assertEq(who, address(0));
        console.log("junk -> ", who);

        Gate gate = new Gate();
        assertEq(gate.signer(), address(0));
        assertTrue(gate.isSigner(keccak256("anything"), 0, 0, 0));

        // The library reverts instead of returning zero.
        vm.expectRevert(ECDSA.ECDSAInvalidSignature.selector);
        this.libRecover(keccak256("anything"), 0, bytes32(uint256(1)), bytes32(uint256(2)));
    }

    function libRecover(bytes32 h, uint8 v, bytes32 r, bytes32 s) external pure returns (address) {
        return ECDSA.recover(h, v, r, s);
    }

    // ---------- replay ----------

    function note(address to, uint256 amount) internal pure returns (bytes32) {
        return MessageHashUtils.toEthSignedMessageHash(keccak256(abi.encode(to, amount)));
    }

    function testNaiveVaultPaysTheSameNoteAgain() public {
        NaiveVault vault = new NaiveVault{value: 3 ether}(alice);
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(aliceKey, note(bob, 1 ether));
        vm.startPrank(bob);
        vault.claim(1 ether, v, r, s);
        assertEq(bob.balance, 1 ether);
        vault.claim(1 ether, v, r, s);
        vault.claim(1 ether, v, r, s);
        vm.stopPrank();
        assertEq(bob.balance, 3 ether);
        assertEq(address(vault).balance, 0);
    }

    // The prefix is the byte 0x19, a fixed text and the length, then the hash.
    function testPrefix() public pure {
        bytes32 h = keccak256("x");
        assertEq(
            MessageHashUtils.toEthSignedMessageHash(h),
            keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", h))
        );
    }

    // ---------- typed data ----------

    function claimDigest(SafeVault vault, address to, uint256 amount, uint256 nonce, uint256 deadline)
        internal view returns (bytes32)
    {
        bytes32 domain = keccak256(
            abi.encode(
                keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
                keccak256("Vault"),
                keccak256("1"),
                block.chainid,
                address(vault)
            )
        );
        bytes32 data = keccak256(abi.encode(vault.CLAIM(), to, amount, nonce, deadline));
        return keccak256(abi.encodePacked(hex"1901", domain, data));
    }

    function sign(bytes32 digest) internal view returns (bytes memory) {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(aliceKey, digest);
        return abi.encodePacked(r, s, v);
    }

    function testSafeVaultUsesTheNoteOnce() public {
        SafeVault vault = new SafeVault{value: 3 ether}(alice);
        uint256 deadline = block.timestamp + 1 days;
        bytes memory sig = sign(claimDigest(vault, bob, 1 ether, 0, deadline));

        vm.startPrank(bob);
        assertEq(vault.nonces(bob), 0);
        vault.claim(1 ether, deadline, sig);
        assertEq(vault.nonces(bob), 1);
        assertEq(bob.balance, 1 ether);

        vm.expectRevert(bytes("bad sig"));
        vault.claim(1 ether, deadline, sig);
        vm.stopPrank();
        assertEq(address(vault).balance, 2 ether);
        assertEq(vault.nonces(bob), 1); // the revert undid the second use
    }

    function testDeadline() public {
        SafeVault vault = new SafeVault{value: 1 ether}(alice);
        uint256 deadline = block.timestamp + 1 days;
        bytes memory sig = sign(claimDigest(vault, bob, 1 ether, 0, deadline));
        vm.warp(deadline + 1);
        vm.prank(bob);
        vm.expectRevert();
        vault.claim(1 ether, deadline, sig);
        assertEq(bob.balance, 0);
    }

    function testDomainPinsContractAndChain() public {
        SafeVault one = new SafeVault{value: 1 ether}(alice);
        SafeVault two = new SafeVault{value: 1 ether}(alice);
        uint256 deadline = block.timestamp + 1 days;
        bytes memory sig = sign(claimDigest(one, bob, 1 ether, 0, deadline));

        vm.prank(bob);
        vm.expectRevert(bytes("bad sig"));
        two.claim(1 ether, deadline, sig);

        uint256 home = block.chainid;
        assertEq(home, 31337); // the chain id the domain card shows
        vm.chainId(10);
        vm.prank(bob);
        vm.expectRevert(bytes("bad sig"));
        one.claim(1 ether, deadline, sig);

        vm.chainId(home);
        vm.prank(bob);
        one.claim(1 ether, deadline, sig);
        assertEq(bob.balance, 1 ether);
        console.log("chain id", home);
    }

    // ---------- permit ----------

    function testPermitApprovesWithoutTheOwnerSending() public {
        PermitToken token = new PermitToken(alice);
        address spender = makeAddr("shop");
        uint256 deadline = block.timestamp + 1 days;
        bytes32 data = keccak256(
            abi.encode(
                keccak256("Permit(address owner,address spender,uint256 value,uint256 nonce,uint256 deadline)"),
                alice, spender, uint256(50), uint256(0), deadline
            )
        );
        (uint8 v, bytes32 r, bytes32 s) =
            vm.sign(aliceKey, MessageHashUtils.toTypedDataHash(token.DOMAIN_SEPARATOR(), data));

        assertEq(alice.balance, 0);
        assertEq(token.nonces(alice), 0);
        vm.prank(relayer);
        token.permit(alice, spender, 50, deadline, v, r, s);
        assertEq(token.allowance(alice, spender), 50);
        assertEq(token.nonces(alice), 1);

        vm.prank(spender);
        token.transferFrom(alice, spender, 50);
        assertEq(token.balanceOf(spender), 50);

        vm.expectPartialRevert(ERC20Permit.ERC2612InvalidSigner.selector);
        token.permit(alice, spender, 50, deadline, v, r, s);
    }

    // ---------- the flipped twin ----------

    function flip(uint8 v, bytes32 s) internal pure returns (uint8, bytes32) {
        return (v == 27 ? 28 : 27, bytes32(N - uint256(s)));
    }

    function testFlippedSignatureGetsPaidTwice() public {
        TwinVault vault = new TwinVault{value: 2 ether}(alice);
        bytes32 n = keccak256("pay Bob 1 ether");
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(aliceKey, n);
        (uint8 v2, bytes32 s2) = flip(v, s);
        assertEq(ecrecover(n, v, r, s), alice);
        assertEq(ecrecover(n, v2, r, s2), alice);

        vm.startPrank(bob);
        vault.claim(n, 1 ether, v, r, s);
        vm.expectRevert(bytes("already used"));
        vault.claim(n, 1 ether, v, r, s);
        vault.claim(n, 1 ether, v2, r, s2);
        vm.stopPrank();
        assertEq(bob.balance, 2 ether);
        assertEq(address(vault).balance, 0);

        console.log("v", v, vm.toString(s));
        console.log("v2", v2, vm.toString(s2));
        console.log("first ->", ecrecover(n, v, r, s));
        console.log("twin  ->", ecrecover(n, v2, r, s2));

        vm.expectRevert(abi.encodeWithSelector(ECDSA.ECDSAInvalidSignatureS.selector, s2));
        this.libRecover(n, v2, r, s2);
    }

    // ---------- packed encoding ----------

    function testPackedValuesBlur() public pure {
        assertEq(abi.encodePacked("a", "bc"), abi.encodePacked("ab", "c"));
        assertEq(keccak256(abi.encodePacked("a", "bc")), keccak256(abi.encodePacked("ab", "c")));
        assertTrue(keccak256(abi.encode("a", "bc")) != keccak256(abi.encode("ab", "c")));
        console.log("packed1", vm.toString(abi.encodePacked("a", "bc")));
        console.log("packed2", vm.toString(abi.encodePacked("ab", "c")));
    }
}
