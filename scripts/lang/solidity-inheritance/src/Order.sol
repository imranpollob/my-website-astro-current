// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// Card: list parents from the most basic to the most specific.
// The other order is in fail/bad_order.sol.
contract Base {}

contract Middle is Base {}

// show:order
contract Last is Base, Middle {}
// end:order
