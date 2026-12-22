// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

/// A plain vault with the textbook share price and no defences.
contract SimpleVault {
    using SafeERC20 for IERC20;

    IERC20 public immutable asset;
    uint256 public totalShares;
    mapping(address => uint256) public shares;

    constructor(IERC20 asset_) {
        asset = asset_;
    }

    // The vault's money is simply its token balance.
    function totalAssets() public view returns (uint256) {
        return asset.balanceOf(address(this));
    }

    function deposit(uint256 amount) external {
        // [price]
        uint256 minted = totalShares == 0
            ? amount
            : amount * totalShares
                / totalAssets();
        // [end]
        shares[msg.sender] += minted;
        totalShares += minted;
        asset.safeTransferFrom(msg.sender, address(this), amount);
    }

    // [redeem]
    function redeem(uint256 sh) external {
        uint256 out = sh * totalAssets()
            / totalShares;
        shares[msg.sender] -= sh;
        totalShares -= sh;
        asset.safeTransfer(msg.sender, out);
    }
    // [end]
}
