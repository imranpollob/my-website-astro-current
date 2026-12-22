// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

interface IBank {
    function ping() external;
}

contract Shop {
    function pay(IBank bank) external payable {
        bank.ping{value: msg.value}();
    }
}
