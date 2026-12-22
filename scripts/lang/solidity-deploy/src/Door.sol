// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// [door]
contract Door {
    uint256 public guests;

    function enter() external {
        require(
          msg.sender.code.length == 0,
          "no contracts");
        guests++;
    }
}
// [end]

// [walker]
contract Walker {
    function walk(Door d) external {
        d.enter();
    }
}
// [end]

// [sneak]
contract Sneak {
    constructor(Door d) {
        d.enter();
    }
}
// [end]
