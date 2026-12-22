// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {IBank, Bank} from "../src/Bank.sol";
import {NaiveShop, Shop} from "../src/Shop.sol";

/// Records who each contract saw as the message sender.
contract Inner {
    address public seen;
    address public origin;

    function ping() external {
        seen = msg.sender;
        origin = tx.origin;
    }
}

contract Outer {
    address public seen;
    Inner public inner;

    constructor(Inner i) {
        inner = i;
    }

    function ping() external {
        seen = msg.sender;
        inner.ping();
    }
}

/// Claims to only read, but writes.
contract LyingBank {
    uint256 public reads;

    function balanceOf(address) external returns (uint256) {
        reads += 1;
        return reads;
    }
}

// [missing]
interface IMissing {
    function withdraw() external;
}
// [end]

contract CallsTest is Test {
    Bank bank;
    Shop shop;
    address alice = makeAddr("alice");

    // shown on the address plates of the cards
    address constant BANK_AT = 0x5615dEB798BB3E4dFa0139dFa1b3D433Cc23b72f;
    address constant SHOP_AT = 0x2e234DAe75C793f67A35089C9d99245E1C58470b;

    function setUp() public {
        bank = new Bank();
        shop = new Shop(address(bank));
        vm.deal(alice, 10 ether);
    }

    function test_AddressesShownOnTheCards() public view {
        assertEq(address(bank), BANK_AT);
        assertEq(address(shop), SHOP_AT);
    }

    function test_EachHopChangesTheSender() public {
        Inner inner = new Inner();
        Outer outer = new Outer(inner);
        vm.prank(alice, alice);
        outer.ping();
        assertEq(outer.seen(), alice);
        assertEq(inner.seen(), address(outer));
        assertEq(inner.origin(), alice);
    }

    function test_NaiveShopIsCreditedInsteadOfAlice() public {
        NaiveShop naive = new NaiveShop(address(bank));
        vm.prank(alice);
        naive.buy{value: 1 ether}();
        assertEq(bank.balanceOf(address(naive)), 1 ether);
        assertEq(bank.balanceOf(alice), 0);
    }

    function test_EtherMovesAlongAndShopKeepsAFee() public {
        vm.prank(alice);
        shop.buy{value: 1 ether}();
        assertEq(alice.balance, 9 ether);
        assertEq(address(shop).balance, 0.1 ether);
        assertEq(address(bank).balance, 0.9 ether);
        assertEq(bank.balanceOf(alice), 0.9 ether);
        assertEq(bank.balanceOf(address(shop)), 0);
        assertEq(shop.sales(alice), 1);
    }

    function test_ReadingThroughTheShop() public {
        vm.prank(alice);
        shop.buy{value: 1 ether}();
        assertEq(shop.savingsOf(alice), 0.9 ether);
    }

    function test_ARevertInTheBankUndoesTheShopToo() public {
        bank.close();
        vm.prank(alice);
        vm.expectRevert(Bank.BankClosed.selector);
        shop.buy{value: 1 ether}();
        assertEq(shop.sales(alice), 0);
        assertEq(alice.balance, 10 ether);
        assertEq(address(shop).balance, 0);
        assertEq(address(bank).balance, 0);
        assertEq(bank.balanceOf(alice), 0);
    }

    // The check runs in the caller, so call through a new frame to catch it.
    function readFrom(address target) external view returns (uint256) {
        // [ask-nobody]
        return IBank(target).balanceOf(alice);
        // [end]
    }

    function payTo(address target) external payable {
        IBank(target).depositFor{value: msg.value}(alice);
    }

    function test_TypedCallToAnAddressWithNoCodeReverts() public {
        address nobody = makeAddr("nobody");
        assertEq(nobody.code.length, 0);
        // a function that returns a value
        // no argument: at high verbosity forge swaps in its own
        // "call to non-contract address" note (see cmd/no-code.sh)
        vm.expectRevert();
        this.readFrom(nobody);
        // a function that returns nothing
        vm.expectRevert();
        this.payTo{value: 1 ether}(nobody);
        assertEq(nobody.balance, 0);
    }

    function test_AnInterfaceIsOnlyAClaim() public {
        // the bank has no withdraw(), and nothing checked that
        vm.expectRevert();
        // [ask-missing]
        IMissing(address(bank)).withdraw();
        // [end]
    }

    function test_AViewCallCannotChangeState() public {
        LyingBank liar = new LyingBank();
        // IBank says balanceOf is view, so the call is a STATICCALL
        vm.expectRevert();
        this.readFrom(address(liar));
        assertEq(liar.reads(), 0);
        // the same function works when the call may write
        assertEq(liar.balanceOf(alice), 1);
    }
}
