// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {ERC20Votes} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Votes.sol";
import {EIP712} from "@openzeppelin/contracts/utils/cryptography/EIP712.sol";

/// A toy tokenized bond. Identity checks on transfers are left out (they are another lesson).
/// Every balance change is checkpointed, so anyone can ask what a wallet held at a past time.
contract BondToken is ERC20, ERC20Votes {
    address public immutable agent; // the issuer's agent: issues, forces moves, recovers wallets
    address public redeemer; // the maturity contract, the only other account that may burn
    mapping(address lost => address replacement) public replacedBy;

    error NotAllowed();

    constructor() ERC20("Toy Bond", "BOND") EIP712("Toy Bond", "1") {
        agent = msg.sender;
    }

    modifier onlyAgent() {
        if (msg.sender != agent) revert NotAllowed();
        _;
    }

    function decimals() public pure override returns (uint8) {
        return 0;
    }

    function issue(address to, uint256 bonds) external onlyAgent {
        _mint(to, bonds);
    }

    function setRedeemer(address account) external onlyAgent {
        redeemer = account;
    }

    function burn(address holder, uint256 bonds) external {
        if (msg.sender != redeemer) revert NotAllowed();
        _burn(holder, bonds);
    }

    /// A court order: moves bonds from now on. It does not touch the history.
    function forcedTransfer(address from, address to, uint256 bonds) external onlyAgent {
        _transfer(from, to, bonds);
    }

    /// A lost key: moves the balance and remembers the replacement.
    function recover(address lost, address replacement) external onlyAgent {
        replacedBy[lost] = replacement;
        _transfer(lost, replacement, balanceOf(lost));
    }

    function clock() public view override returns (uint48) {
        return uint48(block.timestamp);
    }

    function CLOCK_MODE() public pure override returns (string memory) {
        return "mode=timestamp";
    }

    // History is only kept for delegated units, so every holder delegates to itself.
    function _update(address from, address to, uint256 value) internal override(ERC20, ERC20Votes) {
        super._update(from, to, value);
        if (to != address(0) && delegates(to) == address(0)) _delegate(to, to);
    }

    function _delegate(address account, address delegatee) internal override {
        if (account != delegatee) revert NotAllowed();
        super._delegate(account, delegatee);
    }
}
