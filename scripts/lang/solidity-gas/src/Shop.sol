// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Shop {
    uint256 public rate = 3;
    uint256 public total = 1;

    function slow(uint256[] calldata xs) external {
        // [slow]
        for (uint256 i; i < xs.length; i++) {
            total += xs[i] * rate;
        }
        // [end]
    }

    function fast(uint256[] calldata xs) external {
        // [fast]
        uint256 r = rate;
        uint256 sum;
        for (uint256 i; i < xs.length; i++) {
            sum += xs[i] * r;
        }
        total += sum;
        // [end]
    }
}
