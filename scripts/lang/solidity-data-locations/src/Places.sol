// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Places {
    uint256[] public scores;
    mapping(address => uint256) public points;

    function shared() external pure returns (uint256) {
        // [alias]
        uint256[] memory a = new uint256[](2);
        uint256[] memory b = a;
        b[0] = 7;
        // now a[0] is 7 too
        // [end]
        return a[0];
    }

    function save() external {
        // [save]
        uint256[] memory draft =
            new uint256[](1);
        draft[0] = 5;
        scores = draft; // copy
        draft[0] = 9;
        // scores[0] is still 5
        // [end]
    }

    // [total]
    function total(uint256[] calldata list)
        external pure returns (uint256 sum)
    {
        for (uint256 i; i < list.length; i++) {
            sum += list[i];
        }
    }
    // [end]

    function editCopy(uint256[] calldata list)
        external pure returns (uint256)
    {
        // [editcopy]
        uint256[] memory copy = list;
        copy[0] = 100; // allowed
        // [end]
        return copy[0] + list[0];
    }

    function give(address who) external {
        // [mapref]
        mapping(address => uint256) storage m
            = points;
        m[who] = 5; // saved in storage
        // [end]
    }
}
