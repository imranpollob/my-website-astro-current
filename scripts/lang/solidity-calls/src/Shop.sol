// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IBank} from "./Bank.sol";

interface IDeposit {
    function deposit() external payable;
}

/// Forwards with deposit(), so the bank credits the shop itself.
contract NaiveShop {
    IDeposit public bank;

    constructor(address bankAddress) {
        bank = IDeposit(bankAddress);
    }

    // [naive]
    function buy() external payable {
        bank.deposit{value: msg.value}();
    }
    // [end]
}

contract Shop {
    // [wrap]
    IBank public bank;

    constructor(address bankAddress) {
        bank = IBank(bankAddress);
    }
    // [end]

    mapping(address => uint256) public sales;

    // [buy]
    function buy() external payable {
        sales[msg.sender] += 1;
        uint256 fee = msg.value / 10;
        uint256 rest = msg.value - fee;
        bank.depositFor{value: rest}(
            msg.sender
        );
    }
    // [end]

    // [read]
    function savingsOf(address user)
        external
        view
        returns (uint256)
    {
        return bank.balanceOf(user);
    }
    // [end]
}
