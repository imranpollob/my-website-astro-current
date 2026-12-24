// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import {SignatureChecker} from "@openzeppelin/contracts/utils/cryptography/SignatureChecker.sol";

// The app backend's signature check, written in Solidity so one test can run both versions.
contract Backend {
    // Only knows ordinary keys.
    function recoverOnly(address claimed, bytes32 hash, bytes calldata sig) external pure returns (bool) {
        return ECDSA.recover(hash, sig) == claimed;
    }

    // Code at the address? Ask it (ERC-1271). No code? Recover the key.
    function either(address claimed, bytes32 hash, bytes calldata sig) external view returns (bool) {
        return SignatureChecker.isValidSignatureNow(claimed, hash, sig);
    }
}
