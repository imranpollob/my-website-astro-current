// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Casts {
    function widen(uint8 small) public pure returns (uint16 big) {
        big = small;
    }

    function shrink() public pure returns (uint8) {
        // [shrink]
        uint16 big = 300;
        uint8 small = uint8(big);
        // [end]
        return small;
    }

    function checked(uint16 big) public pure returns (uint8) {
        // [guard]
        require(big <= type(uint8).max);
        // [end]
        return uint8(big);
    }

    function cut(uint16 big) public pure returns (uint8) {
        return uint8(big);
    }
}
