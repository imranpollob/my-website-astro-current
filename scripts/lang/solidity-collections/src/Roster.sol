// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Roster {
    mapping(address => uint256) public points;
    // [list]
    address[] public players;
    mapping(address => bool) joined;

    function give(address who, uint256 n)
        external
    {
        if (!joined[who]) {
            joined[who] = true;
            players.push(who);
        }
        points[who] += n;
    }
    // [end]

    // [total]
    function total()
        external view returns (uint256 sum)
    {
        uint256 len = players.length;
        for (uint256 i; i < len; i++) {
            sum += points[players[i]];
        }
    }
    // [end]

    function count() external view returns (uint256) {
        return players.length;
    }
}
