// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Broken {
    mapping(address => uint256) points;

    function count() external view returns (uint256) {
        // [bad]
        return points.length;
        // [end]
    }
}
