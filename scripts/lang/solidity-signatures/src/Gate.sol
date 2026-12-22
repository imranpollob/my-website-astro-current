// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// The bug: the signer is never set, so it is the zero address.
contract Gate {
    // [card]
    address public signer; // never set
    function isSigner(bytes32 h, uint8 v,
        bytes32 r, bytes32 s)
        public view returns (bool)
    {
        address who = ecrecover(h, v, r, s);
        return who == signer;
    }
    // [end]
}
