// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract SloppyRoster {
    mapping(address => uint256) public points;
    address[] public players;

    // [sloppy]
    function give(address who, uint256 n)
        external
    {
        players.push(who);
        points[who] += n;
    }
    // [end]

    function total() external view returns (uint256 sum) {
        for (uint256 i; i < players.length; i++) {
            sum += points[players[i]];
        }
    }

    function count() external view returns (uint256) {
        return players.length;
    }
}
