// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {PaymasterSigner} from "@openzeppelin/contracts/account/paymaster/extensions/PaymasterSigner.sol";
import {IEntryPoint} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {EIP712} from "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import {SignerECDSA} from "@openzeppelin/contracts/utils/cryptography/signers/SignerECDSA.sol";

/// A verifying paymaster: it pays when the app's backend has signed this operation.
contract SponsorPaymaster is PaymasterSigner, SignerECDSA {
    address private immutable owner;

    constructor(address backend) EIP712("SponsorPaymaster", "1") SignerECDSA(backend) {
        owner = msg.sender;
    }

    function entryPoint() public pure override returns (IEntryPoint) {
        return ERC4337Utils.ENTRYPOINT_V08;
    }

    function deposit() external payable {
        _deposit(msg.value);
    }

    function withdraw(address payable to, uint256 value) external {
        require(msg.sender == owner);
        _withdraw(to, value);
    }
}
