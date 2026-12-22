// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

// Card: a child gets what its parent has.
// show:is
contract Owned {
    address public owner = msg.sender;
}

contract Jar is Owned {
    function mine() public view
        returns (bool)
    { return msg.sender == owner; }
}
// end:is

// Cards: virtual and override, and the parent calling the child.
// show:virtual
// show:total
contract Store {
    // end:total
    function fee() public pure virtual
        returns (uint256) { return 5; }
    // end:virtual

    // show:total
    function total(uint256 price)
        public pure returns (uint256)
    { return price + fee(); }
// show:virtual
}
// end:virtual
// end:total

// show:virtual
contract Sale is Store {
    function fee() public pure override
        returns (uint256) { return 1; }
}
// end:virtual

// Card: super.
// show:super
contract Express is Store {
    function fee() public pure override
        returns (uint256)
    {
        return super.fee() + 2;
    }
}
// end:super

// Card: abstract.
// show:abstract
abstract contract Checkout {
    function fee() public pure virtual
        returns (uint256);
    function total(uint256 price)
        public pure returns (uint256)
    { return price + fee(); }
}
// end:abstract

contract Kiosk is Checkout {
    function fee() public pure override returns (uint256) {
        return 3;
    }
}

// Card: interface. No override keyword is needed here (since 0.8.8).
// show:interface
interface ITill {
    function total(uint256 price)
        external pure returns (uint256);
}
contract Stall is ITill {
    function total(uint256 price)
        external pure returns (uint256)
    { return price; }
}
// end:interface
