// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

/// A toy token that only listed holders may receive. A one-line stand-in for real transfer rules.
/// The bond token lists verified investors; the deposit token lists the bank's own customers.
contract ListedToken is ERC20 {
    address public immutable issuer;
    mapping(address => bool) public listed;

    error NotListed(address holder);

    constructor(string memory name_, string memory symbol_) ERC20(name_, symbol_) {
        issuer = msg.sender;
    }

    modifier onlyIssuer() {
        require(msg.sender == issuer, "not the issuer");
        _;
    }

    function decimals() public pure override returns (uint8) {
        return 0;
    }

    function list(address holder, bool on) external onlyIssuer {
        listed[holder] = on;
    }

    function mint(address to, uint256 amount) external onlyIssuer {
        _mint(to, amount);
    }

    function _update(address from, address to, uint256 amount) internal override {
        if (!listed[to]) revert NotListed(to);
        super._update(from, to, amount);
    }
}

/// A cash token that answers false instead of reverting when the money or the permission is missing.
/// ERC-20 allows this, so callers must read the answer.
contract QuietCash is ListedToken {
    constructor() ListedToken("Quiet Cash", "QCASH") {}

    function transferFrom(address from, address to, uint256 amount) public override returns (bool) {
        if (balanceOf(from) < amount || allowance(from, msg.sender) < amount) return false;
        return super.transferFrom(from, to, amount);
    }
}
