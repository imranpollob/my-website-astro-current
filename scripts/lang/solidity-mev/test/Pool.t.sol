// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console2} from "forge-std/Test.sol";
import {Pool} from "../src/Pool.sol";

contract PoolTest is Test {
    Pool pool;

    function setUp() public {
        pool = new Pool();
    }

    function testAlone() public {
        uint256 got = pool.swapAForB(300, 0, block.timestamp);
        assertEq(got, 200);
        assertEq(pool.reserveA(), 900);
        assertEq(pool.reserveB(), 400);
        console2.log("you alone get", got);
    }

    /// A bigger buy gets a worse rate.
    function testBiggerBuyWorseRate() public {
        uint256 small = pool.swapAForB(60, 0, block.timestamp);
        assertEq(small, 54);
        console2.log("buy with 60 gets", small);
    }

    /// The test replays three transactions in the builder's order.
    function testSandwich() public {
        uint256 botB = pool.swapAForB(300, 0, block.timestamp);
        assertEq(botB, 200);
        assertEq(pool.reserveA(), 900);
        assertEq(pool.reserveB(), 400);

        uint256 youB = pool.swapAForB(300, 0, block.timestamp);
        assertEq(youB, 100);
        assertEq(pool.reserveA(), 1200);
        assertEq(pool.reserveB(), 300);

        uint256 botA = pool.swapBForA(botB);
        assertEq(botA, 480);
        assertEq(pool.reserveA(), 720);
        assertEq(pool.reserveB(), 500);

        console2.log("bot buys, gets", botB);
        console2.log("you get only", youB);
        console2.log("bot sells, gets", botA);
    }

    function testMinimumStopsBigSandwich() public {
        uint256 botB = pool.swapAForB(300, 0, block.timestamp);

        vm.expectRevert(abi.encodeWithSelector(Pool.TooLittle.selector, 100, 190));
        pool.swapAForB(300, 190, block.timestamp);

        // the bot has to sell back with nobody behind it
        uint256 back = pool.swapBForA(botB);
        assertEq(back, 300);
        console2.log("bot gets back", back);
    }

    /// The limit caps the loss; it does not remove it.
    function testSmallSandwichFitsUnderTheLimit() public {
        uint256 botB = pool.swapAForB(15, 0, block.timestamp);
        assertEq(botB, 14);
        uint256 youB = pool.swapAForB(300, 190, block.timestamp);
        assertEq(youB, 192);
        uint256 botA = pool.swapBForA(botB);
        assertEq(botA, 31);
        console2.log("small bot puts in 15, gets back", botA);
        console2.log("you still get", youB);
    }

    function testDeadline() public {
        uint256 deadline = block.timestamp + 5 minutes;
        vm.warp(block.timestamp + 1 hours);
        vm.expectRevert(Pool.Expired.selector);
        // [sent]
        pool.swapAForB(300, 190, deadline);
        // [end]
    }

    /// A deadline read inside the same transaction always passes.
    function testDeadlineOfNowNeverExpires() public {
        LazyTrader lazy = new LazyTrader(pool);
        vm.warp(block.timestamp + 365 days);
        assertEq(lazy.swapLater(), 200);
    }
}

contract LazyTrader {
    Pool immutable pool;

    constructor(Pool pool_) {
        pool = pool_;
    }

    function swapLater() external returns (uint256) {
        // [lazy]
        return pool.swapAForB(300, 190,
            block.timestamp);
        // [end]
    }
}
