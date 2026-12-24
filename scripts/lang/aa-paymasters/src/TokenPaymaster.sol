// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {PaymasterERC20} from "@openzeppelin/contracts/account/paymaster/extensions/PaymasterERC20.sol";
import {IEntryPoint, PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

/// Takes tokens for gas: the worst case before the call, the unused part back after it.
/// The rate is a fixed TOY number. A real one needs a price feed.
contract TokenPaymaster is PaymasterERC20 {
    IERC20 private immutable token;
    uint256 public constant TOKENS_PER_ETHER = 1000e18; // toy rate

    constructor(IERC20 token_) {
        token = token_;
    }

    function entryPoint() public pure override returns (IEntryPoint) {
        return ERC4337Utils.ENTRYPOINT_V08;
    }

    function _fetchDetails(PackedUserOperation calldata, bytes32)
        internal
        view
        override
        returns (uint256, IERC20, uint256)
    {
        return (0, token, TOKENS_PER_ETHER);
    }

    function deposit() external payable {
        _deposit(msg.value);
    }
}
