// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract NoLocation {
    struct Player {
        string name;
        uint256 score;
    }
    Player public player = Player("Alice", 50);

    function addPoints() external {
        Player p = player;
        p.score += 10;
    }
}
