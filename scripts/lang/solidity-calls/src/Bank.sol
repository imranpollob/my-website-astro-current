// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// [interface]
interface IBank {
    function depositFor(address user)
        external payable;
    function balanceOf(address user)
        external view returns (uint256);
}
// [end]

contract Bank {
    error BankClosed();

    mapping(address => uint256) public balanceOf;
    bool public closed;

    // [deposit]
    function deposit() external payable {
        balanceOf[msg.sender] += msg.value;
    }
    // [end]

    // [deposit-for]
    function depositFor(address user)
        external
        payable
    {
        if (closed) revert BankClosed();
        balanceOf[user] += msg.value;
    }
    // [end]

    function close() external {
        closed = true;
    }
}
