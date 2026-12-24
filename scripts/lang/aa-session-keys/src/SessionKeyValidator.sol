// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {
    IERC7579Module,
    IERC7579Validator,
    IERC7579Execution,
    MODULE_TYPE_VALIDATOR
} from "@openzeppelin/contracts/interfaces/draft-IERC7579.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";

/// A toy session-key validator, an ERC-7579 module. A key may make one kind of call on one contract,
/// with a cap per day, a budget for gas fees and an end date. It never reads the clock while validating:
/// the operation names its day, and the EntryPoint checks that day against the time.
contract SessionKeyValidator is IERC7579Validator {
    using ERC4337Utils for PackedUserOperation;

    struct Session {
        address target; // the only contract
        bytes4 selector; // the only function, which takes one amount
        uint48 start;
        uint48 end;
        uint256 dayCap;
        uint256 feeBudget;
        uint256 feeUsed;
        uint256[7] spent; // one counter for each day, counted from the start
    }

    error NotAllowed();
    error OverDayCap();
    error OverFeeBudget();

    // The account is the last key, so every slot is "associated with" the account (ERC-7562).
    mapping(address key => mapping(address account => Session)) internal sessions;

    function grant(address key, address target, bytes4 selector, uint256 dayCap, uint256 feeBudget, uint48 lengthDays)
        external
    {
        require(lengthDays > 0 && lengthDays <= 7, NotAllowed());
        delete sessions[key][msg.sender];
        Session storage s = sessions[key][msg.sender];
        s.target = target;
        s.selector = selector;
        s.dayCap = dayCap;
        s.feeBudget = feeBudget;
        s.start = uint48(block.timestamp);
        s.end = uint48(block.timestamp + lengthDays * 1 days);
    }

    function revoke(address key) external {
        delete sessions[key][msg.sender];
    }

    function spent(address key, address account, uint256 day) external view returns (uint256) {
        return sessions[key][account].spent[day];
    }

    function validateUserOp(PackedUserOperation calldata op, bytes32 userOpHash) external returns (uint256) {
        (address key, ECDSA.RecoverError err,) = ECDSA.tryRecover(userOpHash, op.signature);
        Session storage s = sessions[key][msg.sender];
        if (err != ECDSA.RecoverError.NoError || s.end == 0) return ERC4337Utils.SIG_VALIDATION_FAILED;

        // Build the one call this key may make, and compare it byte for byte.
        require(op.callData.length == 196, NotAllowed());
        uint256 amount = uint256(bytes32(op.callData[156:188]));
        bytes memory call_ = abi.encodePacked(s.target, uint256(0), abi.encodeWithSelector(s.selector, amount));
        bytes memory only = abi.encodeCall(IERC7579Execution.execute, (bytes32(0), call_));
        require(keccak256(op.callData) == keccak256(only), NotAllowed());
        require(op.paymasterAndData.length == 0, NotAllowed());

        // The day is in the nonce key, which the signature covers.
        uint256 day = uint32(op.nonce >> 64);
        require(day < 7, NotAllowed());

        // Check and count in one step.
        _count(s, msg.sender, day, amount);
        uint256 fee = (op.verificationGasLimit() + op.callGasLimit() + op.preVerificationGas) * op.maxFeePerGas();
        require(fee <= s.feeBudget - s.feeUsed, OverFeeBudget());
        s.feeUsed += fee;

        // The EntryPoint refuses the operation outside these times.
        uint48 from = s.start + uint48(day * 1 days);
        uint48 until = from + 1 days < s.end ? from + 1 days : s.end;
        return ERC4337Utils.packValidationData(true, from, until);
    }

    function _count(Session storage s, address, uint256 day, uint256 amount) internal virtual {
        require(amount <= s.dayCap - s.spent[day], OverDayCap());
        s.spent[day] += amount;
    }

    /// A session key may send operations. It may never sign messages for the account (ERC-1271).
    function isValidSignatureWithSender(address, bytes32, bytes calldata) external pure returns (bytes4) {
        return 0xffffffff;
    }

    function onInstall(bytes calldata) external {}

    function onUninstall(bytes calldata) external {}

    function isModuleType(uint256 moduleTypeId) external pure returns (bool) {
        return moduleTypeId == MODULE_TYPE_VALIDATOR;
    }
}
