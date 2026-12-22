// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

contract Base {
    string public trail;

    function ping() public virtual {
        // show:base
        add("Base");
        // end:base
    }

    function add(string memory who) internal {
        trail = string.concat(trail, who, " ");
    }
}

contract Left is Base {
    function ping() public virtual override {
        // show:left
        add("Left"); super.ping();
        // end:left
    }
}

contract Right is Base {
    function ping() public virtual override {
        // show:right
        add("Right"); super.ping();
        // end:right
    }
}

// show:child-head
contract Child is Left, Right {
// end:child-head
    function ping() public override(Left, Right) {
        // show:child
        add("Child"); super.ping();
        // end:child
    }
}

// The same two parents, listed the other way round.
contract Swapped is Right, Left {
    function ping() public override(Right, Left) {
        add("Child"); super.ping();
    }
}

// Naming one parent instead of super skips the other.
contract ByName is Left, Right {
    function ping() public override(Left, Right) {
        add("Child"); Left.ping();
    }
}

// Right forgets super: the line stops there.
contract Quiet is Base {
    function ping() public virtual override {
        add("Right");
    }
}

contract Cut is Left, Quiet {
    function ping() public override(Left, Quiet) {
        add("Child"); super.ping();
    }
}
