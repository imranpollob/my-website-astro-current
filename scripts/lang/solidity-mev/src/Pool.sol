// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// A toy swap pool with no fee. It only tracks its two reserves.
/// The product of the reserves stays the same (up to rounding).
contract Pool {
    uint256 public reserveA = 600;
    uint256 public reserveB = 600;

    error Expired();
    error TooLittle(uint256 out, uint256 minOut);

    function swapAForB(uint256 amountIn, uint256 minOut, uint256 deadline)
        external
        returns (uint256 out)
    {
        // [swap]
        if (block.timestamp > deadline)
            revert Expired();
        out = reserveB * amountIn
            / (reserveA + amountIn);
        if (out < minOut)
            revert TooLittle(out, minOut);
        reserveA += amountIn;
        reserveB -= out;
        // [end]
    }

    function swapBForA(uint256 amountIn) external returns (uint256 out) {
        out = reserveA * amountIn / (reserveB + amountIn);
        reserveB += amountIn;
        reserveA -= out;
    }
}
