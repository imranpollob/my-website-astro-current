// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Defaults {
    // [zero]
    bool public open;
    uint256 public count;
    address public owner;
    string public name;
    // [end]
    int256 public delta;
    bytes32 public digest;
    bytes public blob;
}

contract Ranges {
    function limits() public pure returns (uint8, int8, int8, uint256) {
        return (
            // [limits]
            type(uint8).max,
            type(int8).min,
            type(int8).max,
            // [end]
            type(uint256).max
        );
    }

    function aliases() public pure returns (bool) {
        return type(uint).max == type(uint256).max;
    }

    function hashOfHello() public pure returns (bytes32) {
        return keccak256("hello");
    }
}
