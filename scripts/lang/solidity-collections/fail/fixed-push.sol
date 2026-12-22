// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Broken {
    uint256[3] podium;

    function add() external {
        podium.push(1);
    }
}
