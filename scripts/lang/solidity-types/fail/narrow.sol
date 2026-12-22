// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Narrow {
    function shrink() public pure returns (uint8) {
        // [narrow]
        uint16 big = 300;
        uint8 small = big;
        // [end]
        return small;
    }
}
