// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {ERC4626} from "@openzeppelin/contracts/token/ERC20/extensions/ERC4626.sol";

/// OpenZeppelin's vault as it comes: decimal offset zero.
contract OzVault is ERC4626 {
    constructor(IERC20 asset_) ERC4626(asset_) ERC20("Vault Share", "vTKN") {}
}

/// The same vault with three extra decimals on the shares.
// [offset]
contract OffsetVault is ERC4626 {
    function _decimalsOffset()
        internal pure override
        returns (uint8)
    {
        return 3;
    }
    // [end]

    constructor(IERC20 asset_) ERC4626(asset_) ERC20("Vault Share", "vTKN") {}
}
