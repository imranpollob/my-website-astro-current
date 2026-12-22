// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Checkout} from "../src/Family.sol";

contract Factory {
    function make() external {
        new Checkout();
    }
}
