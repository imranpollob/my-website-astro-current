// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IBank} from "../src/Bank.sol";

contract Shop {
    function go(IBank bank) external {
        bank.close();
    }
}
