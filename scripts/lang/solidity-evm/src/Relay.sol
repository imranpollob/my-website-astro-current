// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {LowLevelCall} from "@openzeppelin/contracts/utils/LowLevelCall.sol";

contract Picky {
    error TooSmall(uint256 sent);

    function take(uint256 n) external pure {
        revert TooSmall(n);
    }
}

// Passes a failed call's revert data on, byte for byte.
contract Relay {
    function forward(address to, bytes calldata data) external {
        (bool ok,) = to.call(data);
        if (!ok) LowLevelCall.bubbleRevert();
    }
}
