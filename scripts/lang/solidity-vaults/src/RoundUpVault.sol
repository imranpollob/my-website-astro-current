// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import {Math} from "@openzeppelin/contracts/utils/math/Math.sol";

/// WRONG ON PURPOSE: a deposit rounds the new shares UP, in the user's favour.
contract RoundUpVault {
    using SafeERC20 for IERC20;

    IERC20 public immutable asset;
    uint256 public totalShares;
    mapping(address => uint256) public shares;

    constructor(IERC20 asset_) {
        asset = asset_;
    }

    function totalAssets() public view returns (uint256) {
        return asset.balanceOf(address(this));
    }

    function deposit(uint256 amount) external {
        // [round-up]
        uint256 minted = totalShares == 0
            ? amount
            : Math.ceilDiv(
                amount * totalShares,
                totalAssets()
            );
        // [end]
        shares[msg.sender] += minted;
        totalShares += minted;
        asset.safeTransferFrom(msg.sender, address(this), amount);
    }

    function redeem(uint256 burned) external {
        uint256 out = burned * totalAssets() / totalShares;
        shares[msg.sender] -= burned;
        totalShares -= burned;
        asset.safeTransfer(msg.sender, out);
    }
}
