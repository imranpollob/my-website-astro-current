// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Subtract {
    // show: checked
    function checked(uint256 a, uint256 b)
        external pure returns (uint256)
    {
        return a - b;
    }
    // end: checked

    // show: raw
    function raw(uint256 a, uint256 b)
        external pure returns (uint256 r)
    {
        assembly {
            r := sub(a, b)
        }
    }
    // end: raw
}
