// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Paymaster} from "@openzeppelin/contracts/account/paymaster/Paymaster.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {IEntryPoint, PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

/// BROKEN ON PURPOSE: it only looks at the balance now, and takes the tokens after the call.
contract PostPayPaymaster is Paymaster {
    IERC20 private immutable token;
    uint256 private constant TOKENS_PER_ETHER = 1000; // toy rate

    constructor(IERC20 token_) {
        token = token_;
    }

    function entryPoint() public pure override returns (IEntryPoint) {
        return ERC4337Utils.ENTRYPOINT_V08;
    }

    function _validatePaymasterUserOp(PackedUserOperation calldata userOp, bytes32, uint256 maxCost)
        internal
        view
        override
        returns (bytes memory, uint256)
    {
        uint256 worst = maxCost * TOKENS_PER_ETHER;
        bool enough = token.balanceOf(userOp.sender) >= worst && token.allowance(userOp.sender, address(this)) >= worst;
        return (abi.encode(userOp.sender), enough ? 0 : 1);
    }

    function _postOp(PostOpMode, bytes calldata context, uint256 actualGasCost, uint256) internal override {
        address user = abi.decode(context, (address));
        require(token.transferFrom(user, address(this), actualGasCost * TOKENS_PER_ETHER));
    }

    function deposit() external payable {
        _deposit(msg.value);
    }
}
