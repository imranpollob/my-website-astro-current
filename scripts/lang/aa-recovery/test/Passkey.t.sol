// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {console} from "forge-std/Test.sol";
import {WebAuthn} from "@openzeppelin/contracts/utils/cryptography/WebAuthn.sol";
import {PasskeyTest} from "./Base.sol";

/// OpenZeppelin's WebAuthn check against published vectors and our own answers.
contract PasskeyLibraryTest is PasskeyTest {
    /// WebAuthn Level 3, test vector 16.4.
    function _vectorUv() internal pure returns (bytes memory challenge, WebAuthn.WebAuthnAuth memory a, bytes32 qx, bytes32 qy) {
        challenge = hex"876aa517ba83fdee65fcffdbca4c84eeae5d54f8041a1fc85c991e5bbb273137";
        a.authenticatorData = hex"bfabc37432958b063360d3ad6461c9c4735ae7f8edd46592a5e0f01452b2e4b50500000000";
        a.clientDataJSON = string(bytes(hex"7b2274797065223a22776562617574686e2e676574222c226368616c6c656e6765223a226832716c463771445f65356c5f505f62796b7945377135645650674547685f49584a6b655737736e4d5463222c226f726967696e223a2268747470733a2f2f6578616d706c652e6f7267222c2263726f73734f726967696e223a747275652c22657874726144617461223a22636c69656e74446174614a534f4e206d617920626520657874656e6465642077697468206164646974696f6e616c206669656c647320696e20746865206675747572652c207375636820617320746869733a2039327063545644304162792d713464746d6a36656667227d"));
        a.challengeIndex = 23;
        a.typeIndex = 1;
        a.r = 0xeb12fcf23b12764c0f122e22371fab92e283879fd798f38ee1841c951b6e40e7;
        a.s = 0xc76237ff9db77b3c56f30837cda6a09acfa2e915544e609c0733b1184036d1cf; // as published
        qx = 0x22200a473f90b11078851550d03b4e44a2279f8c4eca27b3153dedfe03e4e97d;
        qy = 0xcbd0be95e746ad6f5a8191be11756e4c0420e72f65b466d39bc56b8b123a9c6e;
    }

    /// WebAuthn Level 3, test vector 16.2.
    function _vectorNoUv() internal pure returns (bytes memory challenge, WebAuthn.WebAuthnAuth memory a, bytes32 qx, bytes32 qy) {
        challenge = hex"39c0e7521417ba54d43e8dc95174f423dee9bf3cd804ff6d65c857c9abf4d408";
        a.authenticatorData = hex"bfabc37432958b063360d3ad6461c9c4735ae7f8edd46592a5e0f01452b2e4b51900000000";
        a.clientDataJSON = string(bytes(hex"7b2274797065223a22776562617574686e2e676574222c226368616c6c656e6765223a224f63446e55685158756c5455506f334a5558543049393770767a7a59425039745a63685879617630314167222c226f726967696e223a2268747470733a2f2f6578616d706c652e6f7267222c2263726f73734f726967696e223a66616c73657d"));
        a.challengeIndex = 23;
        a.typeIndex = 1;
        a.r = 0xf50a4e2e4409249c4a853ba361282f09841df4dd4547a13a87780218deffcd38;
        a.s = 0x8480ac0f0b93538174f575bf11a1dd5d78c6e486013f937295ea13653e331e87; // as published
        qx = 0xafefa16f97ca9b2d23eb86ccb64098d20db90856062eb249c33a9b672f26df61;
        qy = 0x930a56b87a2fca66334b03458abf879717c12cc68ed73290af2e2664796b9220;
    }

    function _flip(WebAuthn.WebAuthnAuth memory a) internal pure {
        a.s = bytes32(P256_N - uint256(a.s));
    }

    function test_PublishedVectorNeedsTheLowSForm() public {
        (bytes memory c, WebAuthn.WebAuthnAuth memory a, bytes32 qx, bytes32 qy) = _vectorUv();
        assertFalse(WebAuthn.verify(c, a, qx, qy)); // high s is refused
        _flip(a); // (r, n - s) signs the same message
        assertTrue(WebAuthn.verify(c, a, qx, qy));
        console.log("vector.high_s_refused", uint256(1));
        console.log("vector.low_s_accepted", uint256(1));
    }

    function test_DefaultAlsoAsksForUserVerification() public view {
        (bytes memory c, WebAuthn.WebAuthnAuth memory a, bytes32 qx, bytes32 qy) = _vectorNoUv();
        _flip(a);
        assertFalse(WebAuthn.verify(c, a, qx, qy)); // no user verification in this one
        assertTrue(WebAuthn.verify(c, a, qx, qy, false));
    }

    function test_AnotherChallengeIsRefused() public view {
        (, WebAuthn.WebAuthnAuth memory a, bytes32 qx, bytes32 qy) = _vectorUv();
        _flip(a);
        assertFalse(WebAuthn.verify(abi.encodePacked(keccak256("another operation")), a, qx, qy));
    }

    function test_TheChainDoesNotReadTheOrigin() public view {
        Passkey memory k = _passkey("alice phone");
        bytes32 hash = keccak256("an operation");
        WebAuthn.WebAuthnAuth memory a = _assertion(k, hash, "https://evil.example", 0x05);
        assertTrue(WebAuthn.verify(abi.encodePacked(hash), a, k.qx, k.qy));
        console.log("chain.other_origin_accepted", uint256(1));
    }

    function test_PresenceWithoutVerificationIsRefused() public view {
        Passkey memory k = _passkey("alice phone");
        bytes32 hash = keccak256("an operation");
        WebAuthn.WebAuthnAuth memory a = _assertion(k, hash, "https://wallet.example", 0x01);
        assertFalse(WebAuthn.verify(abi.encodePacked(hash), a, k.qx, k.qy));
    }
}
