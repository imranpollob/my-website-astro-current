// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract Coin is ERC20 {
    constructor() ERC20("Coin", "COIN") {}

    function mint(address to, uint256 amount) external {
        _mint(to, amount);
    }
}

/// A one-price toy swap: takes coins the caller approved, gives back tickets one for one.
contract Shop {
    Coin public immutable coin;
    mapping(address => uint256) public tickets;

    constructor(Coin coin_) {
        coin = coin_;
    }

    function swap(uint256 amount) external {
        require(coin.transferFrom(msg.sender, address(this), amount));
        tickets[msg.sender] += amount;
    }
}
