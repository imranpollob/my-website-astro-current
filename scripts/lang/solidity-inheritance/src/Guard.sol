// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// pause() has no owner check only to keep the example short.
// show:guard
contract Guarded {
    // end:guard
    uint256 public coins = 10;
    bool public paused;

    function pause() external {
        paused = true;
    }

    // show:guard
    function withdraw() public virtual {
        require(!paused, "paused");
    }
}
// end:guard

// show:leaky
contract Leaky is Guarded {
    function withdraw() public override
    { coins -= 1; }
}
// end:leaky

contract Safe is Guarded {
    function withdraw() public override {
        // show:fix
        super.withdraw();
        // end:fix
        coins -= 1;
    }
}
