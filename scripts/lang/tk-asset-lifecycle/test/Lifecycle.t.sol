// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {BondToken} from "../src/BondToken.sol";
import {CashToken} from "../src/CashToken.sol";
import {CouponClaims, CouponPush, CouponLive} from "../src/Coupon.sol";
import {Redemption} from "../src/Redemption.sol";

contract LifecycleTest is Test {
    uint256 constant COUPON = 25; // dollars per bond
    uint256 constant FACE = 1000; // dollars per bond, repaid at maturity
    uint256 constant TX_CAP = 16_777_216; // EIP-7825

    BondToken bond;
    CashToken cash;
    CouponClaims coupon;
    uint48 record;

    address alice = makeAddr("alice");
    address bob = makeAddr("bob"); // buys only after the record date
    address dave = makeAddr("dave");
    address carol = makeAddr("carol");
    address mallory = makeAddr("mallory");
    address mallory2 = makeAddr("mallory2");

    function setUp() public {
        vm.warp(1_800_000_000);
        bond = new BondToken();
        cash = new CashToken();
        bond.issue(alice, 30);
        bond.issue(dave, 20);
        bond.issue(carol, 10);
        bond.issue(mallory, 40);
        record = uint48(block.timestamp + 1 days); // the list is taken at this moment
        coupon = new CouponClaims(bond, IERC20(address(cash)), record, COUPON);
        cash.mint(address(coupon), 100 * COUPON);
    }

    function _afterRecordDate() internal {
        vm.warp(record + 1);
    }

    function test_listIsNotReadableBeforeTheRecordDate() public {
        vm.expectRevert();
        coupon.claim(alice);
    }

    function test_holderAtRecordDateIsPaid_buyerAfterGetsNothing() public {
        _afterRecordDate();
        vm.prank(alice);
        bond.transfer(bob, 30); // Alice sells after the list was taken
        assertEq(bond.balanceOf(alice), 0);
        assertEq(bond.getPastVotes(alice, record), 30);

        coupon.claim(alice);
        assertEq(cash.balanceOf(alice), 750);

        vm.expectRevert(CouponClaims.NothingOwed.selector);
        coupon.claim(bob);
        console.log("claim.alice_bonds", bond.getPastVotes(alice, record));
        console.log("claim.alice_paid", cash.balanceOf(alice));
    }

    function test_noSecondClaim() public {
        _afterRecordDate();
        coupon.claim(alice);
        vm.expectRevert(CouponClaims.AlreadyClaimed.selector);
        coupon.claim(alice);
    }

    function test_oneFailedClaimStaysAlone_andCanBeRetried() public {
        cash.setFrozen(carol, true);
        _afterRecordDate();
        coupon.claim(alice);
        coupon.claim(dave);
        vm.expectRevert(abi.encodeWithSelector(CashToken.WalletFrozen.selector, carol));
        coupon.claim(carol);
        assertFalse(coupon.claimed(carol)); // the revert undid the mark
        coupon.claim(mallory);
        assertEq(cash.balanceOf(address(coupon)), 10 * COUPON); // exactly what is still owed
        console.log("fail.carol_owed", bond.getPastVotes(carol, record) * COUPON);

        cash.setFrozen(carol, false);
        coupon.claim(carol);
        assertEq(cash.balanceOf(carol), 250);
        assertEq(cash.balanceOf(address(coupon)), 0); // paid in total: the sum of the entitlements
    }

    function test_liveBalancePaysTheSameBondsTwice() public {
        CouponLive live = new CouponLive(bond, IERC20(address(cash)), COUPON);
        cash.mint(address(live), 100 * COUPON);
        _afterRecordDate();
        vm.startPrank(mallory);
        live.claim();
        bond.transfer(mallory2, 40);
        vm.stopPrank();
        vm.prank(mallory2);
        live.claim();
        uint256 took = cash.balanceOf(mallory) + cash.balanceOf(mallory2);
        assertEq(took, 2 * 40 * COUPON);
        console.log("live.mallory_took", took);

        coupon.claim(mallory); // the list-based contract: once, and nothing for the second wallet
        vm.expectRevert(CouponClaims.NothingOwed.selector);
        coupon.claim(mallory2);
        console.log("list.mallory_paid", cash.balanceOf(mallory) - 40 * COUPON);
    }

    function test_lostKeyAfterRecordDate() public {
        _afterRecordDate();
        address daveNew = makeAddr("daveNew");
        bond.recover(dave, daveNew);
        assertEq(bond.balanceOf(daveNew), 20);
        assertEq(bond.getPastVotes(dave, record), 20); // the list still names the old wallet
        assertEq(bond.getPastVotes(daveNew, record), 0);

        address[] memory list = new address[](1);
        list[0] = dave;
        CouponPush blind = new CouponPush(bond, IERC20(address(cash)), record, COUPON, list);
        cash.mint(address(blind), 20 * COUPON);
        blind.pay(0, 1);
        assertEq(cash.balanceOf(dave), 500); // stranded: nobody can sign for this wallet

        vm.expectRevert(CouponClaims.NothingOwed.selector);
        coupon.claim(daveNew);
        coupon.claim(dave);
        assertEq(cash.balanceOf(daveNew), 500);
        console.log("lost.paid_to_new_wallet", cash.balanceOf(daveNew));
    }

    function test_forcedMoveDoesNotRewriteTheList() public {
        _afterRecordDate();
        bond.forcedTransfer(alice, bob, 30);
        coupon.claim(alice);
        vm.expectRevert(CouponClaims.NothingOwed.selector);
        coupon.claim(bob);
        assertEq(cash.balanceOf(alice), 750);
    }

    function test_maturityBurnsAndPaysTogether() public {
        uint256 maturity = block.timestamp + 365 days;
        Redemption redemption = new Redemption(bond, IERC20(address(cash)), maturity, FACE);
        bond.setRedeemer(address(redemption));
        cash.mint(address(redemption), 100 * FACE);

        vm.prank(alice);
        vm.expectRevert(Redemption.NotMatured.selector);
        redemption.redeem();
        vm.warp(maturity);

        cash.setFrozen(alice, true); // the payment fails, so the burn is undone too
        vm.prank(alice);
        vm.expectRevert(abi.encodeWithSelector(CashToken.WalletFrozen.selector, alice));
        redemption.redeem();
        assertEq(bond.balanceOf(alice), 30);
        cash.setFrozen(alice, false);

        address[4] memory all = [alice, carol, dave, mallory];
        for (uint256 i; i < all.length; i++) {
            vm.prank(all[i]);
            redemption.redeem();
        }
        assertEq(cash.balanceOf(alice), 30 * FACE);
        assertEq(bond.totalSupply(), 0);
        console.log("mature.alice_paid", cash.balanceOf(alice));
        console.log("mature.supply_left", bond.totalSupply());
    }
}

/// What the push loop costs. Holders are set up first, then every contract is made cold again.
contract PushGasTest is Test {
    uint256 constant N = 1000;
    uint256 constant TX_CAP = 16_777_216;

    BondToken bond;
    CashToken cash;
    CouponPush push;

    function setUp() public {
        vm.warp(1_800_000_000);
        bond = new BondToken();
        cash = new CashToken();
        address[] memory holders = new address[](N);
        for (uint256 i; i < N; i++) {
            holders[i] = address(uint160(0x100000 + i));
            bond.issue(holders[i], 1 + i % 50);
        }
        uint48 record = uint48(block.timestamp + 1 days);
        push = new CouponPush(bond, IERC20(address(cash)), record, 25, holders);
        cash.mint(address(push), 100_000_000);
        vm.warp(record + 1);
    }

    function _cost(uint256 from, uint256 to) internal returns (uint256 used) {
        vm.cool(address(bond));
        vm.cool(address(cash));
        vm.cool(address(push));
        uint256 before = gasleft();
        push.pay(from, to);
        used = before - gasleft();
    }

    function test_gasPerHolder() public {
        uint256 small = _cost(0, 100);
        uint256 big = _cost(100, 400);
        uint256 per = (big - small) / 200;
        assertGt(per, 30_000); // cold reads and a first write to each new cash balance
        assertApproxEqRel(per * 100, small, 0.03e18); // it grows in a straight line
        console.log("push.per_holder", per);
    }

    function test_wholeListDoesNotFitInOneTransaction() public {
        vm.cool(address(push));
        (bool ok,) = address(push).call{gas: TX_CAP}(abi.encodeCall(push.pay, (0, N)));
        assertFalse(ok);
        assertEq(cash.balanceOf(address(uint160(0x100000))), 0); // all or nothing: nobody was paid
        console.log("push.paid_after_failed_loop", cash.balanceOf(address(uint160(0x100000))));
    }

    function test_aPageFits_butOneFrozenWalletSinksIt() public {
        uint256 snap = vm.snapshotState();
        push.pay{gas: TX_CAP}(0, 300);
        vm.revertToState(snap);
        cash.setFrozen(address(uint160(0x100000 + 150)), true);
        (bool ok,) = address(push).call{gas: TX_CAP}(abi.encodeCall(push.pay, (0, 300)));
        assertFalse(ok);
        assertEq(cash.balanceOf(address(uint160(0x100000))), 0);
    }
}
