// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Club {
    // [struct]
    struct Player {
        uint256 points;
        bool joined;
    }

    mapping(address => Player) public roster;
    // [end]

    function give(address who, uint256 n)
        external
    {
        Player storage p = roster[who];
        p.joined = true;
        p.points += n;
    }
}
