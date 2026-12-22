// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {Players} from "../src/Players.sol";
import {Places} from "../src/Places.sol";

contract PlacesTest is Test {
    Players players;
    Places places;

    function setUp() public {
        players = new Players();
        places = new Places();
    }

    function score() internal view returns (uint256 s) {
        (, s) = players.player();
    }

    // The hook: the call succeeds, the stored score does not move.
    function test_memoryCopyIsNotSaved() public {
        assertEq(score(), 50);
        players.addPoints();
        assertEq(score(), 50);
    }

    // The fix: a storage reference writes through, and it stays between calls.
    function test_storageReferenceIsSaved() public {
        players.addAndSave();
        assertEq(score(), 60);
        players.addAndSave();
        assertEq(score(), 70);
        (string memory name,) = players.player();
        assertEq(name, "Alice");
    }

    function test_memoryToMemoryShares() public view {
        assertEq(places.shared(), 7);
    }

    function test_assignToStateCopies() public {
        places.save();
        assertEq(places.scores(0), 5);
    }

    function test_calldataTotal() public view {
        uint256[] memory list = new uint256[](3);
        (list[0], list[1], list[2]) = (1, 2, 3);
        assertEq(places.total(list), 6);
    }

    // Calldata cannot be written, but a memory copy of it can.
    function test_editAMemoryCopyOfCalldata() public view {
        uint256[] memory list = new uint256[](1);
        list[0] = 1;
        assertEq(places.editCopy(list), 101); // copy 100 plus original 1
    }

    function test_mappingThroughStorageReference() public {
        places.give(address(0xA11CE));
        assertEq(places.points(address(0xA11CE)), 5);
    }
}
