// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {SealedPuzzle} from "../src/SealedPuzzle.sol";

contract SealedPuzzleTest is Test {
    SealedPuzzle puzzle;
    address alice = makeAddr("alice");
    address bot = makeAddr("bot");
    bytes32 salt = keccak256("alice keeps this secret");

    function setUp() public {
        puzzle = new SealedPuzzle(keccak256("tulip"), block.timestamp + 1 days);
    }

    function sealOf(address who, string memory word, bytes32 s) internal pure returns (bytes32) {
        return keccak256(abi.encode(who, word, s));
    }

    function testCommitThenReveal() public {
        bytes32 seal = sealOf(alice, "tulip", salt);
        vm.prank(alice);
        puzzle.commit(seal);

        // the bot copies the seal it saw
        vm.prank(bot);
        puzzle.commit(seal);

        vm.expectRevert(SealedPuzzle.TooEarly.selector);
        vm.prank(alice);
        puzzle.reveal("tulip", salt);

        vm.warp(block.timestamp + 1 days);

        // the bot reads word and salt from alice's reveal and runs it first
        vm.prank(bot);
        vm.expectRevert(SealedPuzzle.Wrong.selector);
        puzzle.reveal("tulip", salt);

        // a fresh commit is too late
        vm.prank(bot);
        vm.expectRevert(SealedPuzzle.Closed.selector);
        puzzle.commit(sealOf(bot, "tulip", salt));

        vm.prank(alice);
        puzzle.reveal("tulip", salt);
        assertEq(puzzle.winner(), alice);
    }

    /// Without a salt, every likely word can be tried against the seal.
    function testNoSaltCanBeGuessed() public view {
        bytes32 weak = keccak256(abi.encode(alice, "tulip"));
        string[3] memory words = ["rose", "daisy", "tulip"];
        uint256 found = 99;
        for (uint256 i; i < words.length; ++i) {
            if (keccak256(abi.encode(alice, words[i])) == weak) found = i;
        }
        assertEq(found, 2);
    }
}
