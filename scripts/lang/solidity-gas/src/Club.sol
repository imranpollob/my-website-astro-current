// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Club {
    address[] public team;
    mapping(address => uint256) public points;

    // [card]
    function join(address who) external {
        team.push(who);
    }

    function reward() external {
        for (uint256 i; i < team.length; i++) {
            points[team[i]] += 1;
        }
    }
    // [end]
}
