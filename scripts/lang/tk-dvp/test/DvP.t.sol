// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {IERC20Errors} from "@openzeppelin/contracts/interfaces/draft-IERC6093.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import {ListedToken, QuietCash} from "../src/Tokens.sol";
import {DvP, NaiveDvP} from "../src/DvP.sol";

contract DvPTest is Test {
    uint256 constant BONDS = 10;
    uint256 constant PRICE = 10_000_000; // dollars
    uint256 constant SHORT = 8_000_000;

    ListedToken bond;
    ListedToken cash;
    DvP dvp;
    address bankB = makeAddr("bank B"); // sells the bond
    address fund = makeAddr("asset manager"); // buys it
    address mallory = makeAddr("mallory");

    function setUp() public {
        bond = new ListedToken("Tokenized Bond", "BOND");
        cash = new ListedToken("Bank A Deposit", "ADEP");
        dvp = new DvP();
        bond.list(bankB, true);
        bond.list(fund, true);
        cash.list(bankB, true);
        cash.list(fund, true);
        bond.mint(bankB, BONDS);
        cash.mint(fund, PRICE);
    }

    function _post(DvP d, IERC20 money) internal returns (uint256 id) {
        vm.prank(bankB);
        id = d.post(fund, bond, money, BONDS, PRICE, block.timestamp + 1 hours);
    }

    function _approve(DvP d, IERC20 money) internal {
        vm.prank(bankB);
        bond.approve(address(d), BONDS);
        vm.prank(fund);
        money.approve(address(d), PRICE);
    }

    function _unmoved(uint256 fundCash) internal view {
        assertEq(bond.balanceOf(bankB), BONDS);
        assertEq(bond.balanceOf(fund), 0);
        assertEq(cash.balanceOf(fund), fundCash);
        assertEq(cash.balanceOf(bankB), 0);
    }

    function test_approvalsMoveNothing() public {
        _post(dvp, cash);
        _approve(dvp, cash);
        _unmoved(PRICE);
    }

    function test_bothLegsSettle() public {
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        vm.prank(fund);
        dvp.settle(id);
        assertEq(bond.balanceOf(fund), BONDS);
        assertEq(cash.balanceOf(bankB), PRICE);
        assertEq(bond.balanceOf(address(dvp)) + cash.balanceOf(address(dvp)), 0);
        console.log("settle.bonds_bought", bond.balanceOf(fund));
        console.log("settle.cash_paid", cash.balanceOf(bankB));
    }

    /// Leg one has already run when leg two fails. The revert undoes it.
    function test_cashShortBondStays() public {
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        vm.prank(fund);
        cash.transfer(bankB, PRICE - SHORT); // the money goes elsewhere first
        vm.prank(fund);
        vm.expectRevert(
            abi.encodeWithSelector(IERC20Errors.ERC20InsufficientBalance.selector, fund, SHORT, PRICE)
        );
        dvp.settle(id);
        assertEq(bond.balanceOf(bankB), BONDS);
        assertEq(bond.balanceOf(fund), 0);
        assertEq(cash.balanceOf(fund), SHORT);
        console.log("short.cash_held", cash.balanceOf(fund));
        console.log("short.bonds_moved", bond.balanceOf(fund));
    }

    /// Bond leg refused: the buyer is not on the bond token's list.
    function test_unlistedBuyerNothingMoves() public {
        bond.list(fund, false);
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        vm.prank(fund);
        vm.expectRevert(abi.encodeWithSelector(ListedToken.NotListed.selector, fund));
        dvp.settle(id);
        _unmoved(PRICE);
    }

    /// Cash leg refused: the seller is not the deposit bank's customer. Leg one is rolled back.
    function test_sellerNotCustomerNothingMoves() public {
        cash.list(bankB, false);
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        vm.prank(fund);
        vm.expectRevert(abi.encodeWithSelector(ListedToken.NotListed.selector, bankB));
        dvp.settle(id);
        _unmoved(PRICE);
    }

    function test_sellerSoldElsewhereNothingMoves() public {
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        address other = makeAddr("other");
        bond.list(other, true);
        vm.prank(bankB);
        bond.transfer(other, BONDS);
        vm.prank(fund);
        vm.expectRevert(abi.encodeWithSelector(IERC20Errors.ERC20InsufficientBalance.selector, bankB, 0, BONDS));
        dvp.settle(id);
        assertEq(cash.balanceOf(fund), PRICE);
    }

    function test_onlyTheNamedBuyer() public {
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        vm.prank(mallory);
        vm.expectRevert(DvP.NotBuyer.selector);
        dvp.settle(id);
        _unmoved(PRICE);
    }

    /// Mallory's own post spends only Mallory's bonds: the seller is whoever posts.
    function test_nobodyElseCanSellBankBsBonds() public {
        _approve(dvp, cash);
        vm.prank(mallory);
        uint256 id = dvp.post(mallory, bond, cash, BONDS, 0, block.timestamp + 1 hours);
        bond.list(mallory, true);
        cash.list(mallory, true);
        vm.prank(mallory);
        vm.expectRevert();
        dvp.settle(id);
        assertEq(bond.balanceOf(bankB), BONDS);
    }

    function test_afterDeadlineNothingMoves() public {
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        vm.warp(block.timestamp + 1 hours + 1);
        vm.prank(fund);
        vm.expectRevert(DvP.Expired.selector);
        dvp.settle(id);
        _unmoved(PRICE);
    }

    function test_settlesOnce() public {
        uint256 id = _post(dvp, cash);
        _approve(dvp, cash);
        vm.prank(fund);
        dvp.settle(id);
        vm.prank(fund);
        vm.expectRevert(DvP.NotBuyer.selector);
        dvp.settle(id);
    }

    // ---------- the token that answers false ----------
    function _quiet(DvP d) internal returns (QuietCash money, uint256 id) {
        money = new QuietCash();
        money.list(bankB, true);
        money.list(fund, true);
        money.mint(fund, SHORT);
        id = _post(d, money);
        _approve(d, money);
    }

    function test_naiveGivesTheBondAway() public {
        DvP naive = new NaiveDvP();
        (QuietCash money, uint256 id) = _quiet(naive);
        vm.prank(fund);
        naive.settle(id); // does not revert
        assertEq(bond.balanceOf(fund), BONDS);
        assertEq(money.balanceOf(bankB), 0);
        assertEq(money.balanceOf(fund), SHORT);
        console.log("naive.buyer_bonds", bond.balanceOf(fund));
        console.log("naive.seller_paid", money.balanceOf(bankB));
    }

    function test_safeTransferStopsIt() public {
        (QuietCash money, uint256 id) = _quiet(dvp);
        vm.prank(fund);
        vm.expectRevert(abi.encodeWithSelector(SafeERC20.SafeERC20FailedOperation.selector, address(money)));
        dvp.settle(id);
        assertEq(bond.balanceOf(bankB), BONDS);
        assertEq(bond.balanceOf(fund), 0);
        console.log("safe.seller_bonds", bond.balanceOf(bankB));
    }
}
