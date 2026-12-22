// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {Jar, Store, Sale, Express, Kiosk, Stall, ITill} from "../src/Family.sol";
import {Child, Swapped, ByName, Cut} from "../src/Diamond.sol";
import {Leaky, Safe} from "../src/Guard.sol";
import {Cafe, House} from "../src/Build.sol";

contract InheritanceTest is Test {
    function test_childGetsParentsStateAndFunctions() public {
        Jar jar = new Jar();
        assertEq(jar.owner(), address(this));
        assertTrue(jar.mine());
        vm.prank(makeAddr("stranger"));
        assertFalse(jar.mine());
    }

    function test_parentCodeUsesTheChildsVersion() public {
        Store store = new Store();
        Sale sale = new Sale();
        assertEq(store.fee(), 5);
        assertEq(sale.fee(), 1);
        assertEq(store.total(10), 15);
        assertEq(sale.total(10), 11);
    }

    function test_superAddsToTheParent() public {
        Express e = new Express();
        assertEq(e.fee(), 7);
    }

    function test_childFillsTheBlank() public {
        Kiosk k = new Kiosk();
        assertEq(k.fee(), 3);
        assertEq(k.total(10), 13);
    }

    function test_talkThroughTheInterface() public {
        ITill till = ITill(address(new Stall()));
        assertEq(till.total(10), 10);
    }

    function test_lastListedParentGoesFirst() public {
        Child c = new Child();
        c.ping();
        assertEq(c.trail(), "Child Right Left Base ");
    }

    function test_swappingTheListSwapsTheOrder() public {
        Swapped s = new Swapped();
        s.ping();
        assertEq(s.trail(), "Child Left Right Base ");
    }

    function test_namingAParentSkipsTheOther() public {
        ByName b = new ByName();
        b.ping();
        assertEq(b.trail(), "Child Left Base ");
    }

    function test_oneMissingSuperCutsTheLine() public {
        Cut c = new Cut();
        c.ping();
        assertEq(c.trail(), "Child Right ");
    }

    function test_forgottenSuperSkipsTheGuard() public {
        Leaky leaky = new Leaky();
        leaky.pause();
        leaky.withdraw();
        assertEq(leaky.coins(), 9);
    }

    function test_superKeepsTheGuard() public {
        Safe safe = new Safe();
        safe.withdraw();
        assertEq(safe.coins(), 9);
        safe.pause();
        vm.expectRevert(bytes("paused"));
        safe.withdraw();
        assertEq(safe.coins(), 9);
    }

    function test_constructorsRunBaseFirst() public {
        assertEq(new House().built(), "Base Left Right Child ");
        assertEq(new Cafe().name(), "Ada");
    }
}
