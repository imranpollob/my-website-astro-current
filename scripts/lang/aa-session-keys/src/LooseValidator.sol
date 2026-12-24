// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {SessionKeyValidator} from "./SessionKeyValidator.sol";

interface ITraded {
    function traded(address account) external view returns (uint256);
}

/// The broken version, for the test only. It checks during validation a total that moves only later,
/// when the trade runs.
contract LooseValidator is SessionKeyValidator {
    function _count(Session storage s, address account, uint256, uint256 amount) internal view override {
        require(ITraded(s.target).traded(account) + amount <= s.dayCap, OverDayCap());
    }
}
