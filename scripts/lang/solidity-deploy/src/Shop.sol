// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// [shop]
contract Shop {
    uint256 public constant FEE = 1234;
    uint256 public immutable price;
    address public owner;
    constructor(uint256 p) {
        require(p > 0, "no price");
        owner = msg.sender;
        price = p;
    }
    // [end]

    // [total]
    function total() external view
        returns (uint256)
    {
        return price + FEE;
    }
    // [end]
}

contract Factory {
    // [open]
    function open(uint256 p)
        external returns (Shop) {
        return new Shop(p);
    }

    function openAt(bytes32 s, uint256 p)
        external returns (Shop) {
        return new Shop{salt: s}(p);
    }
    // [end]

    /// The address openAt(s, p) will use, worked out before anything exists.
    function predict(bytes32 s, uint256 p) external view returns (address) {
        bytes32 codeHash = keccak256(abi.encodePacked(type(Shop).creationCode, abi.encode(p)));
        bytes32 h = keccak256(abi.encodePacked(bytes1(0xff), address(this), s, codeHash));
        return address(uint160(uint256(h)));
    }
}
