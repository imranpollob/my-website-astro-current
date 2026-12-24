// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {EIP712} from "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import {ERC7739} from "@openzeppelin/contracts/utils/cryptography/signers/draft-ERC7739.sol";
import {SignerECDSA} from "@openzeppelin/contracts/utils/cryptography/signers/SignerECDSA.sol";

// The same one-key wallet, with OpenZeppelin's ERC-7739 rehashing: what the owner key
// signs carries this wallet's address and chain id.
contract BoundWallet is ERC7739, SignerECDSA {
    constructor(address owner) EIP712("BoundWallet", "1") SignerECDSA(owner) {}
}
