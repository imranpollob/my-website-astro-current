// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Parent {
    uint256 private secret;
}

contract Kid is Parent {
    function peek() public view returns (uint256) { return secret; }
}
