// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Allowances {
    // [nested]
    mapping(address owner =>
        mapping(address spender => uint256))
        public allowed;

    function approve(address spender,
        uint256 n) external
    {
        allowed[msg.sender][spender] = n;
    }
    // [end]
}
