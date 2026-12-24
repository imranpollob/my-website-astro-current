// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import {MessageHashUtils} from "@openzeppelin/contracts/utils/cryptography/MessageHashUtils.sol";
import {Identity} from "./Identity.sol";

/// Simplified ERC-3643 identity registry, with the claim topics and trusted issuers folded in.
contract IdentityRegistry {
    address public immutable owner;
    mapping(address => bool) public isAgent;
    mapping(address => Identity) public identityOf;
    uint256[] private requiredTopics;
    mapping(uint256 => mapping(address => bool)) public isTrustedIssuer;
    mapping(bytes32 => bool) private revoked;

    constructor() {
        owner = msg.sender;
        isAgent[msg.sender] = true;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "not the owner");
        _;
    }

    modifier onlyAgent() {
        require(isAgent[msg.sender], "not an agent");
        _;
    }

    function addAgent(address agent) external onlyOwner {
        isAgent[agent] = true;
    }

    function addClaimTopic(uint256 topic) external onlyOwner {
        requiredTopics.push(topic);
    }

    function addTrustedIssuer(uint256 topic, address issuer) external onlyOwner {
        isTrustedIssuer[topic][issuer] = true;
    }

    function registerIdentity(address wallet, Identity identity) external onlyAgent {
        identityOf[wallet] = identity;
    }

    function deleteIdentity(address wallet) external onlyAgent {
        delete identityOf[wallet];
    }

    /// The issuer withdraws a claim it signed.
    function revoke(Identity identity, uint256 topic) external {
        revoked[keccak256(abi.encode(identity, topic, msg.sender))] = true;
    }

    /// What an issuer signs: this identity, this topic. A copied claim fails on another identity.
    function claimDigest(Identity identity, uint256 topic) public pure returns (bytes32) {
        return MessageHashUtils.toEthSignedMessageHash(keccak256(abi.encode(identity, topic)));
    }

    function isVerified(address wallet) public view returns (bool) {
        Identity id = identityOf[wallet];
        if (address(id) == address(0)) return false;
        for (uint256 i; i < requiredTopics.length; i++) {
            uint256 topic = requiredTopics[i];
            (address issuer, bytes memory sig) = id.claim(topic);
            if (!isTrustedIssuer[topic][issuer]) return false;
            if (revoked[keccak256(abi.encode(id, topic, issuer))]) return false;
            (address signer,,) = ECDSA.tryRecover(claimDigest(id, topic), sig);
            if (signer != issuer) return false;
        }
        return true;
    }
}
