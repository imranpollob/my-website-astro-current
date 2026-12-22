// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console2} from "forge-std/Test.sol";
import {Puzzle} from "../src/Puzzle.sol";

contract PuzzleTest is Test {
    Puzzle puzzle;
    address alice = makeAddr("alice");
    address bot = makeAddr("bot");

    function setUp() public {
        puzzle = new Puzzle{value: 1 ether}(keccak256("tulip"));
    }

    /// The test replays the builder's order: the bot's copy goes first.
    function testBotCopiesAliceAndGoesFirst() public {
        // what alice broadcasts, readable by anyone
        bytes memory seen = abi.encodeCall(Puzzle.claim, ("tulip"));

        vm.prank(bot);
        (bool ok,) = address(puzzle).call(seen);
        assertTrue(ok);

        vm.prank(alice);
        vm.expectRevert(Puzzle.TooLate.selector);
        puzzle.claim("tulip");

        assertEq(bot.balance, 1 ether);
        assertEq(alice.balance, 0);
    }
}
