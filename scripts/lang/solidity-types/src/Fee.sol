// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Fee {
    // [fee]
    function fee(uint256 amount)
        public pure returns (uint256)
    {
        return amount / 100 * 3;
    }
    // [end]

    function feeFixed(uint256 amount) public pure returns (uint256) {
        return amount * 3 / 100;
    }

    function walk() public pure returns (uint256 a, uint256 b) {
        // [walk]
        uint256 amount = 99;
        uint256 a1 = amount / 100;
        uint256 a2 = a1 * 3;
        uint256 b1 = amount * 3;
        uint256 b2 = b1 / 100;
        // [end]
        return (a2, b2);
    }

    function divide(uint256 x, uint256 y) public pure returns (uint256) {
        return x / y;
    }

    function divideSigned(int256 x, int256 y) public pure returns (int256) {
        return x / y;
    }
}
