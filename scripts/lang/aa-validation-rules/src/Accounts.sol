// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {IAccount, IEntryPoint, PackedUserOperation} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";

/// One shared flag that its keeper can change with a single write.
contract Switch {
    address private immutable keeper = msg.sender;
    bool public open = true;

    function set(bool value) external {
        require(msg.sender == keeper);
        open = value;
    }
}

/// Teaching accounts, not production code.
abstract contract TinyAccount is IAccount {
    address private immutable owner;

    constructor(address owner_) {
        owner = owner_;
    }

    receive() external payable {}

    function validateUserOp(PackedUserOperation calldata op, bytes32 hash, uint256 missing)
        external
        returns (uint256 validationData)
    {
        require(msg.sender == address(ERC4337Utils.ENTRYPOINT_V08));
        (address signer,,) = ECDSA.tryRecover(hash, op.signature);
        validationData = _check(signer == owner);
        if (missing > 0) {
            (bool ok,) = payable(msg.sender).call{value: missing}("");
            require(ok);
        }
    }

    function execute(address to, uint256 value) external {
        require(msg.sender == address(ERC4337Utils.ENTRYPOINT_V08));
        (bool ok,) = to.call{value: value}("");
        require(ok);
    }

    function _check(bool signed) internal virtual returns (uint256);
}

/// Reads only what belongs to itself.
contract PlainAccount is TinyAccount {
    constructor(address owner_) TinyAccount(owner_) {}

    function _check(bool signed) internal pure override returns (uint256) {
        return signed ? 0 : 1;
    }
}

/// Breaks the storage rule: its check reads someone else's flag.
contract SwitchAccount is TinyAccount {
    Switch private immutable flag;

    constructor(address owner_, Switch flag_) TinyAccount(owner_) {
        flag = flag_;
    }

    function _check(bool signed) internal view override returns (uint256) {
        if (!flag.open()) return 1;
        return signed ? 0 : 1;
    }
}

/// Breaks the opcode rule: its check reads the clock.
contract ClockAccount is TinyAccount {
    uint48 private immutable deadline;

    constructor(address owner_, uint48 deadline_) TinyAccount(owner_) {
        deadline = deadline_;
    }

    function _check(bool signed) internal view override returns (uint256) {
        if (block.timestamp > deadline) return 1;
        return signed ? 0 : 1;
    }
}

/// Breaks the opcode rule: its check passes in one exact block only.
contract ExactBlockAccount is TinyAccount {
    constructor(address owner_) TinyAccount(owner_) {}

    function _check(bool signed) internal view override returns (uint256) {
        require(block.number == 12345);
        return signed ? 0 : 1;
    }
}

/// The allowed way: hand the deadline back instead of reading the clock.
contract DeadlineAccount is TinyAccount {
    uint48 private immutable deadline;

    constructor(address owner_, uint48 deadline_) TinyAccount(owner_) {
        deadline = deadline_;
    }

    function _check(bool signed) internal view override returns (uint256) {
        return ERC4337Utils.packValidationData(signed, 0, deadline);
    }
}
