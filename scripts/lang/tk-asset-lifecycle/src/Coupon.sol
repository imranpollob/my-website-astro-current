// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import {BondToken} from "./BondToken.sol";

/// Pull design: pays one coupon from the balances at the record date. Each holder is claimed alone.
contract CouponClaims {
    using SafeERC20 for IERC20;

    BondToken public immutable bond;
    IERC20 public immutable cash;
    uint48 public immutable recordTime;
    uint256 public immutable perBond;
    mapping(address holder => bool) public claimed;

    error AlreadyClaimed();
    error NothingOwed();

    event Paid(address indexed holder, address indexed payee, uint256 amount);

    constructor(BondToken bond_, IERC20 cash_, uint48 recordTime_, uint256 perBond_) {
        (bond, cash, recordTime, perBond) = (bond_, cash_, recordTime_, perBond_);
    }

    /// Anyone may call it; the money only goes to the listed holder, or its recovery wallet.
    function claim(address holder) external {
        if (claimed[holder]) revert AlreadyClaimed();
        uint256 amount = bond.getPastVotes(holder, recordTime) * perBond;
        if (amount == 0) revert NothingOwed();
        claimed[holder] = true;
        address payee = holder;
        while (bond.replacedBy(payee) != address(0)) payee = bond.replacedBy(payee);
        cash.safeTransfer(payee, amount);
        emit Paid(holder, payee, amount);
    }
}

/// Push design, kept to be measured: one transaction walks the holder list and pays.
contract CouponPush {
    using SafeERC20 for IERC20;

    BondToken public immutable bond;
    IERC20 public immutable cash;
    uint48 public immutable recordTime;
    uint256 public immutable perBond;
    address[] public holders;

    constructor(BondToken bond_, IERC20 cash_, uint48 recordTime_, uint256 perBond_, address[] memory holders_) {
        (bond, cash, recordTime, perBond) = (bond_, cash_, recordTime_, perBond_);
        holders = holders_;
    }

    /// Pays holders[from] up to, not including, holders[to]. A toy: it does not remember what it paid.
    function pay(uint256 from, uint256 to) external {
        for (uint256 i = from; i < to; i++) {
            address holder = holders[i];
            cash.safeTransfer(holder, bond.getPastVotes(holder, recordTime) * perBond);
        }
    }
}

/// The classic mistake: pay from the balance held right now.
contract CouponLive {
    using SafeERC20 for IERC20;

    BondToken public immutable bond;
    IERC20 public immutable cash;
    uint256 public immutable perBond;
    mapping(address => bool) public claimed;

    constructor(BondToken bond_, IERC20 cash_, uint256 perBond_) {
        (bond, cash, perBond) = (bond_, cash_, perBond_);
    }

    function claim() external {
        require(!claimed[msg.sender]);
        claimed[msg.sender] = true;
        cash.safeTransfer(msg.sender, bond.balanceOf(msg.sender) * perBond);
    }
}
