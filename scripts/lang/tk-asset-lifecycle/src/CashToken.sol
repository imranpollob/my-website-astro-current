// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

/// A toy deposit token in whole dollars. The bank can freeze a wallet, and then it cannot receive.
contract CashToken is ERC20 {
    address public immutable bank;
    mapping(address => bool) public frozen;

    error WalletFrozen(address wallet);

    constructor() ERC20("Toy Deposit", "USDd") {
        bank = msg.sender;
    }

    function decimals() public pure override returns (uint8) {
        return 0;
    }

    function mint(address to, uint256 amount) external {
        require(msg.sender == bank);
        _mint(to, amount);
    }

    function setFrozen(address wallet, bool value) external {
        require(msg.sender == bank);
        frozen[wallet] = value;
    }

    function _update(address from, address to, uint256 value) internal override {
        if (frozen[to]) revert WalletFrozen(to);
        super._update(from, to, value);
    }
}
