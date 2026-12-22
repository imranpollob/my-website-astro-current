// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Players {
    // [record]
    struct Player {
        string name;
        uint256 score;
    }
    Player public player =
        Player("Alice", 50);
    // [end]

    // [copy]
    function addPoints() external {
        Player memory p = player;
        p.score += 10;
    }
    // [end]

    // [ref]
    function addAndSave() external {
        Player storage p = player;
        p.score += 10;
    }
    // [end]
}
