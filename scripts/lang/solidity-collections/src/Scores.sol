// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Scores {
    // [arrays]
    uint256[3] public podium;
    uint256[] public scores;

    function change() external {
        scores.push(10);
        scores.push(20);
        scores.pop();
    }
    // [end]

    function add(uint256 n) external {
        scores.push(n);
    }

    // [erase]
    function erase(uint256 i) external {
        delete scores[i];
    }
    // [end]

    // [remove]
    function remove(uint256 i) external {
        uint256 last = scores.length - 1;
        scores[i] = scores[last];
        scores.pop();
    }
    // [end]

    function average() external view returns (uint256 sum) {
        for (uint256 i; i < scores.length; i++) {
            sum += scores[i];
        }
        sum /= scores.length;
    }

    function all() external view returns (uint256[] memory) {
        return scores;
    }
}
