// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IERC1271} from "@openzeppelin/contracts/interfaces/IERC1271.sol";
import {SignerECDSA} from "@openzeppelin/contracts/utils/cryptography/signers/SignerECDSA.sol";

// A smart wallet with one owner key. It checks the hash exactly as it is handed in,
// so nothing in the check names this wallet.
contract PlainWallet is IERC1271, SignerECDSA {
    constructor(address owner) SignerECDSA(owner) {}

    // [card]
    function isValidSignature(bytes32 hash, bytes calldata sig)
        public
        view
        returns (bytes4)
    {
        return _rawSignatureValidation(hash, sig)
            ? IERC1271.isValidSignature.selector
            : bytes4(0xffffffff);
    }
    // [end]

    function rotate(address next) external {
        require(msg.sender == signer(), "not owner");
        _setSigner(next);
    }
}
