// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

/// Delivery versus payment on one ledger. Teaching code, not audited.
/// The seller posts the exact terms. Both sides approve this contract. The buyer's call is the yes.
/// The contract never holds a token: it moves both legs straight from one side to the other.
contract DvP {
    using SafeERC20 for IERC20;

    struct Trade {
        address seller;
        address buyer;
        IERC20 bond;
        IERC20 cash;
        uint256 bonds;
        uint256 price;
        uint256 deadline;
    }

    uint256 public lastId;
    mapping(uint256 => Trade) public trades;

    error NotBuyer();
    error Expired();

    /// Only the seller can post a trade that spends the seller's bonds. Terms cannot be edited.
    function post(address buyer, IERC20 bond, IERC20 cash, uint256 bonds, uint256 price, uint256 deadline)
        external
        returns (uint256 id)
    {
        id = ++lastId;
        trades[id] = Trade(msg.sender, buyer, bond, cash, bonds, price, deadline);
    }

    function settle(uint256 id) external {
        Trade memory t = trades[id];
        require(msg.sender == t.buyer, NotBuyer());
        require(block.timestamp <= t.deadline, Expired());
        delete trades[id];
        _swap(t);
    }

    function _swap(Trade memory t) internal virtual {
        t.bond.safeTransferFrom(t.seller, t.buyer, t.bonds); // leg one
        t.cash.safeTransferFrom(t.buyer, t.seller, t.price); // leg two
    }
}

/// The classic mistake: the answer from each transfer is thrown away.
contract NaiveDvP is DvP {
    function _swap(Trade memory t) internal override {
        t.bond.transferFrom(t.seller, t.buyer, t.bonds);
        t.cash.transferFrom(t.buyer, t.seller, t.price); // a false here is ignored
    }
}
