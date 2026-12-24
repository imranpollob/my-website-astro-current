// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {EntryPoint} from "account-abstraction/core/EntryPoint.sol";
import {PackedUserOperation as EpUserOp} from "account-abstraction/interfaces/PackedUserOperation.sol";
import {PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {Base64} from "@openzeppelin/contracts/utils/Base64.sol";
import {WebAuthn} from "@openzeppelin/contracts/utils/cryptography/WebAuthn.sol";
import {RecoverableAccount} from "../src/RecoverableAccount.sol";

/// Makes passkey answers the way a phone would, with a test key.
abstract contract PasskeyTest is Test {
    uint256 constant P256_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551;

    struct Passkey {
        uint256 secret;
        bytes32 qx;
        bytes32 qy;
    }

    function _passkey(string memory label) internal pure returns (Passkey memory k) {
        k.secret = uint256(keccak256(bytes(label))) % (P256_N - 1) + 1;
        (uint256 x, uint256 y) = vm.publicKeyP256(k.secret);
        (k.qx, k.qy) = (bytes32(x), bytes32(y));
    }

    function _id(Passkey memory k) internal pure returns (bytes32) {
        return keccak256(abi.encode(k.qx, k.qy));
    }

    /// flags: 0x01 user present, 0x04 user verified.
    function _assertion(Passkey memory k, bytes32 challenge, string memory origin, bytes1 flags)
        internal
        pure
        returns (WebAuthn.WebAuthnAuth memory a)
    {
        a.authenticatorData = abi.encodePacked(sha256("wallet.example"), flags, uint32(0));
        a.clientDataJSON = string.concat(
            '{"type":"webauthn.get","challenge":"',
            Base64.encodeURL(abi.encodePacked(challenge)),
            '","origin":"',
            origin,
            '"}'
        );
        a.typeIndex = 1;
        a.challengeIndex = 23;
        bytes32 digest = sha256(abi.encodePacked(a.authenticatorData, sha256(bytes(a.clientDataJSON))));
        (bytes32 r, bytes32 s) = vm.signP256(k.secret, digest);
        if (uint256(s) > P256_N / 2) s = bytes32(P256_N - uint256(s));
        (a.r, a.s) = (r, s);
    }
}
