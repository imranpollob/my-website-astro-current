// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Account as BaseSmartAccount} from "@openzeppelin/contracts/account/Account.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {IEntryPoint} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {SignerECDSA} from "@openzeppelin/contracts/utils/cryptography/signers/SignerECDSA.sol";
import {Clones} from "@openzeppelin/contracts/proxy/Clones.sol";

/// A teaching account, not production code: one owner key, one call at a time.
contract AliceAccount is BaseSmartAccount, SignerECDSA {
    address private immutable factory;

    constructor() SignerECDSA(address(0)) {
        factory = msg.sender;
    }

    /// Called once by the factory, in the same step that creates the account.
    function init(address owner) external {
        require(msg.sender == factory && signer() == address(0));
        _setSigner(owner);
    }

    function entryPoint() public pure override returns (IEntryPoint) {
        return ERC4337Utils.ENTRYPOINT_V08;
    }

    function execute(address to, uint256 value, bytes calldata data) external onlyEntryPoint {
        (bool ok, bytes memory result) = to.call{value: value}(data);
        if (!ok) {
            assembly ("memory-safe") {
                revert(add(result, 32), mload(result))
            }
        }
    }
}

interface ISenderCreatorSource {
    function senderCreator() external view returns (address);
}

/// The address depends on the owner, so nobody else can claim it.
contract AccountFactory {
    error OnlyEntryPointPath();

    address public immutable implementation = address(new AliceAccount());

    function getAddress(address owner, bytes32 salt) public view returns (address) {
        return Clones.predictDeterministicAddress(implementation, keccak256(abi.encode(owner, salt)));
    }

    function createAccount(address owner, bytes32 salt) external returns (address account) {
        address creator = ISenderCreatorSource(address(ERC4337Utils.ENTRYPOINT_V08)).senderCreator();
        if (msg.sender != creator) revert OnlyEntryPointPath();
        account = getAddress(owner, salt);
        if (account.code.length == 0) {
            Clones.cloneDeterministic(implementation, keccak256(abi.encode(owner, salt)));
            AliceAccount(payable(account)).init(owner);
        }
    }
}
