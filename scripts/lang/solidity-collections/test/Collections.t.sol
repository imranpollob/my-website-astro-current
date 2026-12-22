// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {Points} from "../src/Points.sol";
import {Roster} from "../src/Roster.sol";
import {SloppyRoster} from "../src/SloppyRoster.sol";
import {Scores} from "../src/Scores.sol";
import {Club} from "../src/Club.sol";
import {Allowances} from "../src/Allowances.sol";

contract CollectionsTest is Test {
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");
    address carol = makeAddr("carol");
    address dave = makeAddr("dave");

    function test_every_key_reads_zero() public {
        Points p = new Points();
        p.give(alice, 30);
        p.give(bob, 20);
        p.give(carol, 50);
        assertEq(p.points(alice), 30);
        assertEq(p.points(bob), 20);
        assertEq(p.points(carol), 50);
        // never written, still answers
        assertEq(p.points(dave), 0);
        assertEq(p.points(address(0xdead)), 0);
        // written zero looks exactly like never written
        p.give(dave, 0);
        assertEq(p.points(dave), p.points(address(0xbeef)));
    }

    function test_key_list_can_be_walked() public {
        Roster r = new Roster();
        r.give(alice, 30);
        r.give(bob, 20);
        r.give(carol, 50);
        assertEq(r.count(), 3);
        assertEq(r.total(), 100);
        // a second gift does not list alice twice
        r.give(alice, 5);
        assertEq(r.count(), 3);
        assertEq(r.total(), 105);
        assertEq(r.players(0), alice);
        assertEq(r.players(1), bob);
        assertEq(r.players(2), carol);
    }

    function test_push_without_check_counts_twice() public {
        SloppyRoster r = new SloppyRoster();
        r.give(alice, 10);
        r.give(alice, 10);
        assertEq(r.points(alice), 20);
        assertEq(r.count(), 2);
        assertEq(r.total(), 40);
    }

    function test_push_pop_length() public {
        Scores s = new Scores();
        s.change();
        uint256[] memory a = s.all();
        assertEq(a.length, 1);
        assertEq(a[0], 10);
        assertEq(s.podium(2), 0);
    }

    function filled() internal returns (Scores s) {
        s = new Scores();
        s.add(10);
        s.add(20);
        s.add(30);
        s.add(40);
    }

    function test_delete_leaves_a_hole() public {
        Scores s = filled();
        assertEq(s.average(), 25);
        s.erase(1);
        uint256[] memory a = s.all();
        assertEq(a.length, 4);
        assertEq(a[0], 10);
        assertEq(a[1], 0);
        assertEq(a[2], 30);
        assertEq(a[3], 40);
        // the hole still counts: 80 / 4, not 80 / 3
        assertEq(s.average(), 20);
        assertEq(uint256(80) / 3, 26);
    }

    function test_swap_and_pop() public {
        Scores s = filled();
        s.remove(1);
        uint256[] memory a = s.all();
        assertEq(a.length, 3);
        assertEq(a[0], 10);
        assertEq(a[1], 40);
        assertEq(a[2], 30);
        assertEq(s.average(), 26);
    }

    function test_remove_last_item() public {
        Scores s = filled();
        s.remove(3);
        uint256[] memory a = s.all();
        assertEq(a.length, 3);
        assertEq(a[2], 30);
    }

    function test_mapping_of_structs() public {
        Club c = new Club();
        (uint256 pts, bool joined) = c.roster(carol);
        assertEq(pts, 0);
        assertFalse(joined);
        c.give(bob, 0);
        (pts, joined) = c.roster(bob);
        assertEq(pts, 0);
        assertTrue(joined);
    }

    function test_nested_mapping() public {
        Allowances t = new Allowances();
        vm.prank(alice);
        t.approve(bob, 50);
        assertEq(t.allowed(alice, bob), 50);
        assertEq(t.allowed(bob, alice), 0);
        assertEq(t.allowed(alice, carol), 0);
    }

    function test_growing_loop_runs_out_of_gas() public {
        Roster r = new Roster();
        for (uint160 i = 1; i <= 3; i++) r.give(address(i), 1);
        vm.cool(address(r)); // a fresh transaction: every slot is cold
        (bool small,) = address(r).staticcall{gas: 100_000}(abi.encodeCall(r.total, ()));
        assertTrue(small);
        for (uint160 i = 4; i <= 100; i++) r.give(address(i), 1);
        vm.cool(address(r));
        (bool big,) = address(r).staticcall{gas: 100_000}(abi.encodeCall(r.total, ()));
        assertFalse(big);
    }
}
