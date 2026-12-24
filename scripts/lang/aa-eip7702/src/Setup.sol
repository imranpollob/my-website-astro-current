// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";

// A delegate that needs setup: it lets one trusted signer move the money. Delegating runs no setup code.

/// Wrong: whoever calls first chooses the trusted signer.
contract OpenSetup {
    address public trusted;

    function initialize(address signer) external {
        require(trusted == address(0), "already set");
        trusted = signer;
    }

    function pay(address payable to, uint256 amount) external {
        require(msg.sender == trusted, "not trusted");
        (bool ok,) = to.call{value: amount}("");
        require(ok);
    }

    receive() external payable {}
}

/// Right: the account's own key must have signed the choice.
contract SignedSetup {
    address public trusted;

    function initialize(address signer, bytes calldata signature) external {
        require(trusted == address(0), "already set");
        bytes32 hash = keccak256(abi.encode("setup", block.chainid, address(this), signer));
        require(ECDSA.recover(hash, signature) == address(this), "not the account");
        trusted = signer;
    }

    function pay(address payable to, uint256 amount) external {
        require(msg.sender == trusted, "not trusted");
        (bool ok,) = to.call{value: amount}("");
        require(ok);
    }

    receive() external payable {}
}
