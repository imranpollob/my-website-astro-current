// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {Identity} from "./Identity.sol";
import {IdentityRegistry} from "./IdentityRegistry.sol";
import {Compliance} from "./Compliance.sol";

/// Fund shares as a simplified ERC-3643-style permissioned token. Teaching code: not the T-REX contracts.
contract FundToken is ERC20 {
    IdentityRegistry public immutable registry;
    Compliance public immutable compliance;
    address public immutable agent;
    bool public paused;
    mapping(address => bool) public isFrozen;
    mapping(address => uint256) public frozenTokens;

    error Paused();
    error Frozen();
    error NotEnoughFree();
    error NotVerified();
    error RulesRefuse();

    constructor(IdentityRegistry registry_, Compliance compliance_) ERC20("Fund Share", "FUND") {
        registry = registry_;
        compliance = compliance_;
        agent = msg.sender;
        compliance_.bindToken(address(this));
    }

    modifier onlyAgent() {
        require(msg.sender == agent, "not an agent");
        _;
    }

    function decimals() public pure override returns (uint8) {
        return 0;
    }

    /// Every ordinary move passes here: transfer, transferFrom and mint.
    function _update(address from, address to, uint256 amount) internal override {
        if (paused) revert Paused();
        if (isFrozen[from] || isFrozen[to]) revert Frozen();
        if (from != address(0) && amount > balanceOf(from) - frozenTokens[from]) revert NotEnoughFree();
        if (!registry.isVerified(to)) revert NotVerified();
        if (!compliance.canTransfer(from, to, amount)) revert RulesRefuse();
        super._update(from, to, amount);
        compliance.transferred(from, to, amount);
    }

    /// Ask before sending. Read only, so the answer can be out of date when the transfer lands.
    function wouldPass(address from, address to, uint256 amount) external view returns (bool) {
        return !paused && !isFrozen[from] && !isFrozen[to] && amount <= balanceOf(from) - frozenTokens[from]
            && registry.isVerified(to) && compliance.canTransfer(from, to, amount);
    }

    function mint(address to, uint256 amount) external onlyAgent {
        _mint(to, amount);
    }

    function setPaused(bool on) external onlyAgent {
        paused = on;
    }

    function setAddressFrozen(address wallet, bool on) external onlyAgent {
        isFrozen[wallet] = on;
    }

    function freezePartialTokens(address wallet, uint256 amount) external onlyAgent {
        require(frozenTokens[wallet] + amount <= balanceOf(wallet), "more than the balance");
        frozenTokens[wallet] += amount;
    }

    /// The agent's override: only the receiver must be verified. No freeze, pause or offering rule applies.
    function forcedTransfer(address from, address to, uint256 amount) public onlyAgent {
        if (!registry.isVerified(to)) revert NotVerified();
        uint256 free = balanceOf(from) - frozenTokens[from];
        if (amount > free) frozenTokens[from] -= amount - free;
        super._update(from, to, amount); // goes around the checks above
        compliance.transferred(from, to, amount);
    }

    /// A lost key: move everything to a new wallet that the same investor's identity already lists.
    function recoveryAddress(address lost, address fresh, Identity identity) external onlyAgent {
        require(balanceOf(lost) > 0, "nothing to recover");
        require(address(registry.identityOf(lost)) == address(identity) && identity.isKey(fresh), "not this investor's wallet");
        uint256 amount = balanceOf(lost);
        uint256 held = frozenTokens[lost];
        bool whole = isFrozen[lost];
        registry.registerIdentity(fresh, identity);
        forcedTransfer(lost, fresh, amount);
        frozenTokens[fresh] += held; // the freezes travel with the shares
        if (whole) isFrozen[fresh] = true;
        registry.deleteIdentity(lost);
    }
}
