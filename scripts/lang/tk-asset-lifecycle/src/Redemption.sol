// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import {BondToken} from "./BondToken.sol";

/// At maturity: the bond is burned and the principal paid, in one transaction.
contract Redemption {
    using SafeERC20 for IERC20;

    BondToken public immutable bond;
    IERC20 public immutable cash;
    uint256 public immutable maturity;
    uint256 public immutable face;

    error NotMatured();

    constructor(BondToken bond_, IERC20 cash_, uint256 maturity_, uint256 face_) {
        (bond, cash, maturity, face) = (bond_, cash_, maturity_, face_);
    }

    function redeem() external {
        if (block.timestamp < maturity) revert NotMatured();
        uint256 bonds = bond.balanceOf(msg.sender);
        bond.burn(msg.sender, bonds);
        cash.safeTransfer(msg.sender, bonds * face);
    }
}
