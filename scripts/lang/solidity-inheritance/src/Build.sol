// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// Card: a parent with a constructor.
// show:ctor
contract Named {
    string public name;
    constructor(string memory n) {
        name = n;
    }
}
contract Cafe is Named {
    constructor() Named("Ada") {}
}
// end:ctor

// Constructors run from the most basic contract to the most derived.
contract Ground {
    string public built;

    constructor() {
        note("Base");
    }

    function note(string memory who) internal {
        built = string.concat(built, who, " ");
    }
}

contract WestWing is Ground {
    constructor() {
        note("Left");
    }
}

contract EastWing is Ground {
    constructor() {
        note("Right");
    }
}

contract House is WestWing, EastWing {
    constructor() {
        note("Child");
    }
}
