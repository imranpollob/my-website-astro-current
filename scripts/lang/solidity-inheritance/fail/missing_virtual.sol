// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Store {
    function fee() public pure returns (uint256) { return 5; }
}

contract Sale is Store {
    function fee() public pure override returns (uint256) { return 1; }
}
