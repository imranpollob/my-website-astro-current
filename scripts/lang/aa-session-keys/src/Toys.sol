// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

/// A stand-in for USDC, with six decimals.
contract ToyUSDC is ERC20("Toy USDC", "USDC") {
    function decimals() public pure override returns (uint8) {
        return 6;
    }

    function mint(address to, uint256 amount) external {
        _mint(to, amount);
    }
}

/// A stand-in for the exchange contract. `trade` takes the caller's USDC.
contract ToyExchange {
    ToyUSDC public immutable usdc;
    mapping(address account => uint256) public traded;

    constructor(ToyUSDC token) {
        usdc = token;
    }

    function trade(uint256 amount) external {
        traded[msg.sender] += amount;
        require(usdc.transferFrom(msg.sender, address(this), amount));
    }
}
