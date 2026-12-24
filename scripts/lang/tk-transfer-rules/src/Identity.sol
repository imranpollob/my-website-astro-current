// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// Toy stand-in for an ONCHAINID identity contract: one investor, their wallet keys and their claims.
/// A claim is only the issuer and the issuer's signature; the documents behind it stay off chain.
contract Identity {
    struct Claim {
        address issuer;
        bytes signature;
    }

    address public immutable manager;
    mapping(address => bool) public isKey;
    mapping(uint256 => Claim) private claims;

    constructor(address manager_) {
        manager = manager_;
    }

    modifier onlyManager() {
        require(msg.sender == manager, "not the manager");
        _;
    }

    function addKey(address wallet) external onlyManager {
        isKey[wallet] = true;
    }

    function addClaim(uint256 topic, address issuer, bytes calldata signature) external onlyManager {
        claims[topic] = Claim(issuer, signature);
    }

    function claim(uint256 topic) external view returns (address, bytes memory) {
        Claim storage c = claims[topic];
        return (c.issuer, c.signature);
    }
}
