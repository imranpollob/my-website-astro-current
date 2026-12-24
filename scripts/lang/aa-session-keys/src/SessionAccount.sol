// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IEntryPoint} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {MODULE_TYPE_VALIDATOR} from "@openzeppelin/contracts/interfaces/draft-IERC7579.sol";
import {AccountERC7579} from "@openzeppelin/contracts/account/extensions/draft-AccountERC7579.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {SignerECDSA} from "@openzeppelin/contracts/utils/cryptography/signers/SignerECDSA.sol";

/// Alice's account: her own key is the signer, and the session-key validator is a module.
/// The nonce key's first twenty bytes pick the module; without one, the owner's key is checked.
contract SessionAccount is AccountERC7579, SignerECDSA {
    constructor(address owner, address validator) SignerECDSA(owner) {
        _installModule(MODULE_TYPE_VALIDATOR, validator, "");
    }

    function entryPoint() public pure override returns (IEntryPoint) {
        return ERC4337Utils.ENTRYPOINT_V08;
    }

    /// Without a module in the nonce key, only Alice's own key counts.
    function _rawSignatureValidation(bytes32 hash, bytes calldata signature)
        internal
        view
        override(AccountERC7579, SignerECDSA)
        returns (bool)
    {
        return SignerECDSA._rawSignatureValidation(hash, signature);
    }
}
