// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {Fee} from "../src/Fee.sol";
import {Defaults, Ranges} from "../src/Values.sol";
import {Price, EighteenToken, SixToken} from "../src/Money.sol";
import {Casts} from "../src/Casts.sol";

contract TypesTest is Test {
    function test_DivideFirstCollapsesToZero() public {
        Fee f = new Fee();
        assertEq(f.fee(99), 0);
        assertEq(f.feeFixed(99), 2);
        (uint256 a, uint256 b) = f.walk();
        assertEq(a, 0);
        assertEq(b, 2);
    }

    function test_DivisionRoundsTowardZero() public {
        Fee f = new Fee();
        assertEq(f.divide(7, 2), 3);
        assertEq(f.divideSigned(-7, 2), -3);
        assertEq(f.divide(9, 10), 0);
    }

    function test_ZeroValues() public {
        Defaults d = new Defaults();
        assertFalse(d.open());
        assertEq(d.count(), 0);
        assertEq(d.owner(), address(0));
        assertEq(d.name(), "");
        assertEq(d.delta(), 0);
        assertEq(d.digest(), bytes32(0));
        assertEq(d.blob().length, 0);
    }

    function test_Ranges() public {
        Ranges r = new Ranges();
        (uint8 umax, int8 imin, int8 imax, uint256 big) = r.limits();
        assertEq(umax, 255);
        assertEq(imin, -128);
        assertEq(imax, 127);
        assertEq(big, type(uint256).max);
        assertTrue(r.aliases());
    }

    function test_SampleValuesOnTheCards() public {
        Ranges r = new Ranges();
        assertEq(r.hashOfHello(), 0x1c8aff950685c2ed4bc3174f3472287b56d9517b9c948127319a09a7a36deac8);
        assertEq(makeAddr("alice"), 0x328809Bc894f92807417D2dAD6b7C998c1aFdac6);
        assertEq(bytes("hello").length, 5);
    }

    function test_EtherIsWholeWei() public {
        Price p = new Price();
        assertEq(p.price(), 1_500_000_000_000_000_000);
        assertEq(uint256(1 ether), 10 ** 18);
        assertEq(p.price(), 15 * 10 ** 17);
    }

    function test_TokenDecimals() public {
        assertEq(new EighteenToken().decimals(), 18);
        SixToken six = new SixToken();
        assertEq(six.decimals(), 6);
        six.mint(address(this), 1_500_000);
        assertEq(six.balanceOf(address(this)), 1_500_000);
    }

    function test_GuardRejectsValuesThatDoNotFit() public {
        Casts c = new Casts();
        assertEq(c.checked(44), 44);
        assertEq(c.checked(255), 255);
        vm.expectRevert();
        c.checked(300);
    }

    function test_CastCutsHighBitsWithoutRevert() public {
        Casts c = new Casts();
        assertEq(c.shrink(), 44);
        assertEq(c.cut(300), 44);
        assertEq(c.widen(44), 44);
        assertEq(uint256(300) % 256, 44);
    }
}
