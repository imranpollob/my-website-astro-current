// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Identity} from "./Identity.sol";
import {IdentityRegistry} from "./IdentityRegistry.sol";

/// Toy compliance contract with one rule: at most `cap` investors. It counts identities, not wallets.
contract Compliance {
    IdentityRegistry public immutable registry;
    uint256 public immutable cap;
    address public token;
    uint256 public investorCount;
    mapping(Identity => uint256) public holdings;

    constructor(IdentityRegistry registry_, uint256 cap_) {
        registry = registry_;
        cap = cap_;
    }

    function bindToken(address token_) external {
        require(token == address(0), "already bound");
        token = token_;
    }

    function canTransfer(address from, address to, uint256 amount) external view returns (bool) {
        Identity toId = registry.identityOf(to);
        if (holdings[toId] > 0) return true; // already an investor: no new seat
        if (from != address(0) && holdings[registry.identityOf(from)] == amount) return true; // the seat changes hands
        return investorCount < cap;
    }

    /// The token reports every move, including mints (from zero) and burns (to zero).
    function transferred(address from, address to, uint256 amount) external {
        require(msg.sender == token, "only the token");
        if (from != address(0)) {
            Identity id = registry.identityOf(from);
            holdings[id] -= amount;
            if (holdings[id] == 0) investorCount--;
        }
        if (to != address(0)) {
            Identity id = registry.identityOf(to);
            if (holdings[id] == 0 && amount > 0) investorCount++;
            holdings[id] += amount;
        }
    }
}
