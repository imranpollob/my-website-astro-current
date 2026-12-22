// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Base {}

contract Middle is Base {}

contract Last is Middle, Base {}
