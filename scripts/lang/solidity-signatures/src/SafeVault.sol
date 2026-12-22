// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import {EIP712} from "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import {Nonces} from "@openzeppelin/contracts/utils/Nonces.sol";
import {Payer} from "./Payer.sol";

// The same vault with typed data, a domain, a nonce, a deadline and a vetted recover.
contract SafeVault is Payer, EIP712, Nonces {
    using ECDSA for bytes32;

    bytes32 public constant CLAIM = keccak256(
        "Claim(address to,uint256 amount,uint256 nonce,uint256 deadline)"
    );

    constructor(address owner_) payable Payer(owner_) EIP712("Vault", "1") {}

    function claim(uint256 amount, uint256 deadline, bytes calldata sig) external {
        // [card]
        require(block.timestamp <= deadline);
        uint256 nonce = _useNonce(msg.sender);
        bytes32 data = keccak256(abi.encode(
            CLAIM, msg.sender, amount,
            nonce, deadline));
        bytes32 digest = _hashTypedDataV4(data);
        address who = digest.recover(sig);
        require(who == owner, "bad sig");
        _pay(amount);
        // [end]
    }
}
