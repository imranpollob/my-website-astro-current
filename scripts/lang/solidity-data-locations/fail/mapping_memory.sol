// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract MappingMemory {
    function f() external pure {
        mapping(address => uint256) memory m;
    }
}
