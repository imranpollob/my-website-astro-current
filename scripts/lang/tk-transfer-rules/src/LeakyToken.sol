// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {IdentityRegistry} from "./IdentityRegistry.sol";

/// The mistake: the check guards transfer only, so transferFrom walks around it.
contract LeakyToken is ERC20 {
    IdentityRegistry private immutable registry;

    constructor(IdentityRegistry registry_) ERC20("Leaky", "LEAK") {
        registry = registry_;
        _mint(msg.sender, 100);
    }

    function transfer(address to, uint256 amount) public override returns (bool) {
        require(registry.isVerified(to), "not verified");
        return super.transfer(to, amount);
    }
}
