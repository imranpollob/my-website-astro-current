// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, stdError} from "forge-std/Test.sol";
import {Counter} from "../src/Counter.sol";
import {Subtract} from "../src/Subtract.sol";
import {Relay, Picky} from "../src/Relay.sol";

contract EvmTest is Test {
    // The nine bytes on the cards: PUSH1 2, PUSH1 3, ADD, PUSH1 0, SSTORE, STOP.
    function test_nineBytesStoreFive() public {
        address program = makeAddr("program");
        vm.etch(program, hex"600260030160005500");
        (bool ok,) = program.call("");
        assertTrue(ok);
        assertEq(uint256(vm.load(program, bytes32(0))), 5);
    }

    function test_checkedSubtractionPanics() public {
        Subtract s = new Subtract();
        vm.expectRevert(stdError.arithmeticError);
        s.checked(3, 10);
    }

    function test_assemblySubtractionWraps() public {
        Subtract s = new Subtract();
        uint256 r = s.raw(3, 10);
        assertEq(r, type(uint256).max - 6);
        assertEq(vm.toString(r), "115792089237316195423570985008687907853269984665640564039457584007913129639929");
    }

    function test_dispatcherRoutesBySelector() public {
        Counter c = new Counter();
        assertEq(bytes4(keccak256("add(uint256)")), bytes4(0x1003e2d2));
        assertEq(bytes4(keccak256("count()")), bytes4(0x06661abd));
        (bool ok,) = address(c).call(abi.encodeWithSelector(bytes4(0x1003e2d2), 5));
        assertTrue(ok);
        assertEq(c.count(), 5);
    }

    function test_unknownSelectorReverts() public {
        Counter c = new Counter();
        (bool ok,) = address(c).call(hex"deadbeef");
        assertFalse(ok);
    }

    function test_relayPassesTheExactError() public {
        Relay relay = new Relay();
        Picky picky = new Picky();
        vm.expectRevert(abi.encodeWithSelector(Picky.TooSmall.selector, 7));
        relay.forward(address(picky), abi.encodeCall(Picky.take, (7)));
    }
}
