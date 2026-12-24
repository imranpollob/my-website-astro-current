// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {ShopWallet} from "../src/ShopWallet.sol";

contract ShopWalletTest is Test {
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");
    address mallory = makeAddr("mallory");
    address payable supplier = payable(makeAddr("supplier"));
    ShopWallet wallet;

    function setUp() public {
        wallet = new ShopWallet(alice, bob);
        vm.deal(address(wallet), 10 ether);
        vm.deal(alice, 3 ether);
    }

    /// A plain account: no code, so no rule. One call from it moves everything.
    function testPlainAccountMovesEverythingAtOnce() public {
        assertEq(alice.code.length, 0);
        uint256 before = alice.balance;
        vm.prank(alice);
        (bool ok,) = supplier.call{value: before}("");
        assertTrue(ok);
        assertEq(alice.balance, 0);
        assertEq(supplier.balance, before);
        console.log("plain.before_milli", before / 1e15);
        console.log("plain.after_milli", alice.balance / 1e15);
    }

    function testSmallPaymentNeedsOneOwner() public {
        vm.prank(bob);
        wallet.pay(supplier, 0.5 ether, 1);
        assertEq(address(wallet).balance, 9.5 ether);
        console.log("walk.start_milli", uint256(10 ether / 1e15));
        console.log("walk.limit_milli", wallet.LIMIT() / 1e15);
        console.log("walk.small_milli", uint256(0.5 ether / 1e15));
        console.log("walk.after_small_milli", address(wallet).balance / 1e15);
    }

    function testBigPaymentNeedsBothOwners() public {
        vm.prank(bob);
        wallet.pay(supplier, 0.5 ether, 1);

        vm.prank(bob);
        vm.expectRevert(ShopWallet.NeedsSecondOwner.selector);
        wallet.pay(supplier, 5 ether, 2);
        assertEq(address(wallet).balance, 9.5 ether);

        // Bob's own approval does not count as the second one.
        vm.startPrank(bob);
        wallet.approve(supplier, 5 ether, 2);
        vm.expectRevert(ShopWallet.NeedsSecondOwner.selector);
        wallet.pay(supplier, 5 ether, 2);
        vm.stopPrank();

        vm.prank(alice);
        wallet.approve(supplier, 5 ether, 2);
        vm.prank(bob);
        wallet.pay(supplier, 5 ether, 2);
        assertEq(address(wallet).balance, 4.5 ether);

        assertEq(supplier.balance, 5.5 ether);
        console.log("walk.supplier_milli", supplier.balance / 1e15);

        vm.prank(bob);
        vm.expectRevert(ShopWallet.AlreadyPaid.selector);
        wallet.pay(supplier, 5 ether, 2);
        console.log("walk.big_milli", uint256(5 ether / 1e15));
        console.log("walk.after_big_milli", address(wallet).balance / 1e15);
    }

    function testStrangerRefused() public {
        vm.prank(mallory);
        vm.expectRevert(ShopWallet.NotOwner.selector);
        wallet.pay(supplier, 0.5 ether, 1);
        assertEq(address(wallet).balance, 10 ether);
    }

    /// The trap: the limit is per payment, so one owner splits a big payment.
    function testOneOwnerDrainsWithSmallPayments() public {
        uint256 count;
        vm.startPrank(bob);
        while (address(wallet).balance > 0) {
            wallet.pay(supplier, wallet.LIMIT(), count);
            count++;
        }
        vm.stopPrank();
        assertEq(count, 10);
        assertEq(address(wallet).balance, 0);
        console.log("split.payments", count);
        console.log("split.after_milli", address(wallet).balance / 1e15);
    }

    /// The contract never acts by itself: a year passes and nothing moves.
    function testContractWaitsForACaller() public {
        vm.warp(block.timestamp + 365 days);
        vm.roll(block.number + 2_628_000);
        assertEq(address(wallet).balance, 10 ether);
        assertGt(address(wallet).code.length, 0);
        vm.prank(alice);
        wallet.pay(supplier, 0.5 ether, 1);
        assertEq(address(wallet).balance, 9.5 ether);
        console.log("idle.days", uint256(365));
        console.log("idle.balance_milli", uint256(10 ether / 1e15));
    }
}
