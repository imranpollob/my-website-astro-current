// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract Price {
    // [price]
    uint256 public price = 1.5 ether;
    // [end]
}

contract EighteenToken is ERC20("Eighteen", "E18") {}

contract SixToken is ERC20("Six", "SIX") {
    function decimals() public pure override returns (uint8) {
        return 6;
    }

    function mint(address to, uint256 amount) external {
        _mint(to, amount);
    }
}
