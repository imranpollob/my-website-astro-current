// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// Two toy delegates that both use slot 0, for different things.

/// First code Alice borrows: a limit on payments made through it.
contract LimitCode {
    uint256 public limit; // slot 0

    function setLimit(uint256 newLimit) external {
        require(msg.sender == address(this), "only the account");
        limit = newLimit;
    }

    function pay(address payable to, uint256 amount) external {
        require(msg.sender == address(this), "only the account");
        require(amount <= limit, "over the limit");
        (bool ok,) = to.call{value: amount}("");
        require(ok);
    }

    receive() external payable {}
}

/// Later code with a different layout: slot 0 now names a trusted signer.
contract TrustCode {
    address public trusted; // slot 0

    receive() external payable {}
}
