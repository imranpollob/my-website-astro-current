// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// Measures what each line of one call costs, with gasleft().
contract Steps {
    uint256 public total = 40;
    uint256 public last = 1;

    event Spent(uint256 math, uint256 coldRead, uint256 write, uint256 warmRead);

    function deposit(uint256 x) external {
        uint256 g0 = gasleft();
        // [math]
        uint256 bonus = x * 2 + 5;
        // [end]
        uint256 g1 = gasleft();
        // [cold]
        uint256 old = total;
        // [end]
        uint256 g2 = gasleft();
        // [write]
        total = old + bonus;
        // [end]
        uint256 g3 = gasleft();
        // [warm]
        uint256 seen = total;
        // [end]
        uint256 g4 = gasleft();
        last = seen;
        emit Spent(g0 - g1, g1 - g2, g2 - g3, g3 - g4);
    }
}
