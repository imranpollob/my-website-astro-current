// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// A teaching wallet, not production code: two owners, and a per-payment limit.
/// Payments above the limit need the other owner's approval first.
contract ShopWallet {
    uint256 public constant LIMIT = 1 ether;

    address public immutable first;
    address public immutable second;

    mapping(bytes32 payment => mapping(address owner => bool)) public approved;
    mapping(bytes32 payment => bool) public used;

    error NotOwner();
    error NeedsSecondOwner();
    error AlreadyPaid();

    constructor(address first_, address second_) {
        first = first_;
        second = second_;
    }

    receive() external payable {}

    modifier onlyOwner() {
        if (msg.sender != first && msg.sender != second) revert NotOwner();
        _;
    }

    function approve(address to, uint256 amount, uint256 id) external onlyOwner {
        approved[keccak256(abi.encode(to, amount, id))][msg.sender] = true;
    }

    // [card]
    function pay(address payable to, uint256 amount, uint256 id) external onlyOwner {
        bytes32 payment = keccak256(abi.encode(to, amount, id));
        address other = msg.sender == first ? second : first;
        if (used[payment]) revert AlreadyPaid();
        if (amount > LIMIT && !approved[payment][other]) revert NeedsSecondOwner();
        used[payment] = true;
        (bool ok,) = to.call{value: amount}("");
        require(ok);
    }
    // [end]
}
