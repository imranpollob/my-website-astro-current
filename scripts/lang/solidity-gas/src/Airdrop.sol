// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Airdrop {
    mapping(address => uint256) public points;

    // [card]
    function drop(address[] calldata who)
        external
    {
        for (uint256 i; i < who.length; i++) {
            points[who[i]] = 100;
        }
    }
    // [end]
}
