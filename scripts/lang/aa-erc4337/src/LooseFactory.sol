// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Clones} from "@openzeppelin/contracts/proxy/Clones.sol";
import {AliceAccount} from "./AliceAccount.sol";

/// BROKEN ON PURPOSE: the owner is left out of the address, so anyone can claim it.
contract LooseFactory {
    address public immutable implementation = address(new AliceAccount());

    function getAddress(bytes32 salt) public view returns (address) {
        return Clones.predictDeterministicAddress(implementation, salt);
    }

    function createAccount(address owner, bytes32 salt) external returns (address account) {
        account = getAddress(salt);
        if (account.code.length == 0) {
            Clones.cloneDeterministic(implementation, salt);
            AliceAccount(payable(account)).init(owner);
        }
    }
}
