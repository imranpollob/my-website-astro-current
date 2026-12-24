// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Account as BaseSmartAccount} from "@openzeppelin/contracts/account/Account.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {IEntryPoint} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {SignerECDSA} from "@openzeppelin/contracts/utils/cryptography/signers/SignerECDSA.sol";
import {Clones} from "@openzeppelin/contracts/proxy/Clones.sol";

/// A teaching account, not production code: one owner key, a small batch of calls.
contract SwapAccount is BaseSmartAccount, SignerECDSA {
    address private immutable factory;

    constructor() SignerECDSA(address(0)) {
        factory = msg.sender;
    }

    function init(address owner) external {
        require(msg.sender == factory && signer() == address(0));
        _setSigner(owner);
    }

    function entryPoint() public pure override returns (IEntryPoint) {
        return ERC4337Utils.ENTRYPOINT_V08;
    }

    function executeBatch(address[] calldata to, bytes[] calldata data) external onlyEntryPoint {
        for (uint256 i; i < to.length; i++) {
            (bool ok, bytes memory result) = to[i].call(data[i]);
            if (!ok) {
                assembly ("memory-safe") {
                    revert(add(result, 32), mload(result))
                }
            }
        }
    }
}

interface ISenderCreatorSource {
    function senderCreator() external view returns (address);
}

contract SwapAccountFactory {
    error OnlyEntryPointPath();

    address public immutable implementation = address(new SwapAccount());

    function getAddress(address owner) public view returns (address) {
        return Clones.predictDeterministicAddress(implementation, keccak256(abi.encode(owner)));
    }

    function createAccount(address owner) external returns (address account) {
        address creator = ISenderCreatorSource(address(ERC4337Utils.ENTRYPOINT_V08)).senderCreator();
        if (msg.sender != creator) revert OnlyEntryPointPath();
        account = getAddress(owner);
        if (account.code.length == 0) {
            Clones.cloneDeterministic(implementation, keccak256(abi.encode(owner)));
            SwapAccount(payable(account)).init(owner);
        }
    }
}
