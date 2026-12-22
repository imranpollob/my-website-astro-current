// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Points {
    // [give]
    mapping(address => uint256)
        public points;

    function give(address who, uint256 n)
        external
    {
        points[who] += n;
    }
    // [end]
}
