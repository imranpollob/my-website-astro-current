// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Fees {
    // [card]
    uint256 public fromStorage = 3;
    uint256 public immutable fromDeploy;
    uint256 public constant FIXED = 3;
    // [end]

    event Spent(uint256 stored, uint256 immut, uint256 fixedValue);

    constructor() {
        fromDeploy = 3;
    }

    function readAll() external {
        uint256 g0 = gasleft();
        uint256 a = fromStorage;
        uint256 g1 = gasleft();
        uint256 b = fromDeploy;
        uint256 g2 = gasleft();
        uint256 c = FIXED;
        uint256 g3 = gasleft();
        require(a == b && b == c);
        emit Spent(g0 - g1, g1 - g2, g2 - g3);
    }
}
