// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Account as BaseSmartAccount} from "@openzeppelin/contracts/account/Account.sol";
import {ERC4337Utils} from "@openzeppelin/contracts/account/utils/ERC4337Utils.sol";
import {IEntryPoint} from "@openzeppelin/contracts/interfaces/IERC4337.sol";
import {WebAuthn} from "@openzeppelin/contracts/utils/cryptography/WebAuthn.sol";

/// A teaching account, not production code. Passkeys sign for it, guardians can replace them.
contract RecoverableAccount is BaseSmartAccount {
    uint256 public constant THRESHOLD = 2;
    uint256 public constant DELAY = 48 hours;

    uint256 public epoch; // a recovery starts a new one, so every old passkey stops counting
    uint256 public round; // a cancel or a change starts a new one, so old approvals stop counting
    bytes32 public pendingKey;
    uint256 public readyAt;

    mapping(uint256 => mapping(bytes32 => bool)) private _passkeys;
    mapping(address => bool) public isGuardian;
    mapping(bytes32 => mapping(address => bool)) private _approved;
    mapping(bytes32 => uint256) private _approvals;
    mapping(bytes32 => uint256) public changeReadyAt;

    event RecoveryStarted(bytes32 newKey, uint256 readyAt);
    event GuardianChangeQueued(address guardian, bool allowed, uint256 readyAt);

    error NotGuardian();
    error AlreadyPending();
    error AlreadyApproved();
    error TooEarly();

    constructor(bytes32 key, address[3] memory guardians) {
        _passkeys[0][key] = true;
        for (uint256 i; i < 3; ++i) {
            isGuardian[guardians[i]] = true;
        }
    }

    function entryPoint() public pure override returns (IEntryPoint) {
        return ERC4337Utils.ENTRYPOINT_V08;
    }

    function keyId(bytes32 qx, bytes32 qy) public pure returns (bytes32) {
        return keccak256(abi.encode(qx, qy));
    }

    function isPasskey(bytes32 key) public view returns (bool) {
        return _passkeys[epoch][key];
    }

    function execute(address to, uint256 value) external onlyEntryPoint {
        (bool ok,) = to.call{value: value}("");
        require(ok);
    }

    // ---------- recovery ----------

    function approveRecovery(bytes32 newKey) external {
        require(isGuardian[msg.sender], NotGuardian());
        require(readyAt == 0, AlreadyPending());
        bytes32 id = keccak256(abi.encode(round, newKey));
        require(!_approved[id][msg.sender], AlreadyApproved());
        _approved[id][msg.sender] = true;
        if (++_approvals[id] == THRESHOLD) {
            pendingKey = newKey;
            readyAt = block.timestamp + DELAY;
            emit RecoveryStarted(newKey, readyAt);
        }
    }

    /// Needs a current passkey.
    function cancelRecovery() external onlyEntryPointOrSelf {
        _clearRecovery();
    }

    /// Anyone may call it once the wait is over.
    function finishRecovery() external {
        require(readyAt != 0 && block.timestamp >= readyAt, TooEarly());
        _passkeys[++epoch][pendingKey] = true;
        _clearRecovery();
    }

    function _clearRecovery() private {
        ++round;
        delete pendingKey;
        delete readyAt;
    }

    // ---------- more passkeys ----------

    function addPasskey(bytes32 key) external onlyEntryPointOrSelf {
        _passkeys[epoch][key] = true;
    }

    function removePasskey(bytes32 key) external onlyEntryPointOrSelf {
        _passkeys[epoch][key] = false;
    }

    // ---------- guardian changes wait too ----------

    function queueGuardian(address guardian, bool allowed) external onlyEntryPointOrSelf {
        uint256 at = block.timestamp + DELAY;
        changeReadyAt[_change(guardian, allowed)] = at;
        emit GuardianChangeQueued(guardian, allowed, at);
    }

    function cancelGuardian(address guardian, bool allowed) external onlyEntryPointOrSelf {
        delete changeReadyAt[_change(guardian, allowed)];
    }

    function applyGuardian(address guardian, bool allowed) external {
        bytes32 id = _change(guardian, allowed);
        uint256 at = changeReadyAt[id];
        require(at != 0 && block.timestamp >= at, TooEarly());
        delete changeReadyAt[id];
        isGuardian[guardian] = allowed;
        _clearRecovery();
    }

    /// The epoch is part of the id, so a recovery voids what the old key had queued.
    function _change(address guardian, bool allowed) private view returns (bytes32) {
        return keccak256(abi.encode(epoch, guardian, allowed));
    }

    // ---------- the signature check ----------

    /// The signature names which passkey signed, then carries its WebAuthn answer.
    function _rawSignatureValidation(bytes32 hash, bytes calldata signature) internal view override returns (bool) {
        (bytes32 qx, bytes32 qy, WebAuthn.WebAuthnAuth memory auth) =
            abi.decode(signature, (bytes32, bytes32, WebAuthn.WebAuthnAuth));
        return isPasskey(keyId(qx, qy)) && WebAuthn.verify(abi.encodePacked(hash), auth, qx, qy);
    }
}
