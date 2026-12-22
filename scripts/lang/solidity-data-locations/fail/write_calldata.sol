// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract WriteCalldata {
    function bump(uint256[] calldata list)
        external
        pure
    {
        list[0] = 100;
    }
}
