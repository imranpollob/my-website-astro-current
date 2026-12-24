// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

/// Toy tokens and a toy swap (one in, one out). Nothing here has a real price.
contract ToyToken is ERC20 {
    constructor(string memory symbol_) ERC20(symbol_, symbol_) {}

    function mint(address to, uint256 amount) external {
        _mint(to, amount);
    }
}

contract ToySwap {
    ToyToken public immutable tokenIn;
    ToyToken public immutable tokenOut;

    constructor(ToyToken in_, ToyToken out_) {
        tokenIn = in_;
        tokenOut = out_;
    }

    function swap(uint256 amount) external {
        require(tokenIn.transferFrom(msg.sender, address(this), amount));
        tokenOut.mint(msg.sender, amount);
    }
}
