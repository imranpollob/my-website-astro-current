// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import "../src/Payments.sol";

contract PaymentsTest is Test {
    address alice = makeAddr("alice");
    address carol = makeAddr("carol");

    // ---- three ways ----

    function test_AllThreePayAPlainAccount() public {
        Sender s = new Sender{value: 3 ether}();
        s.useTransfer(payable(alice));
        assertTrue(s.useSend(payable(alice)));
        s.useCall(alice);
        assertEq(alice.balance, 3 ether);
    }

    function test_TransferToSmartWalletFails() public {
        Sender s = new Sender{value: 1 ether}();
        SmartWallet w = new SmartWallet();
        vm.expectRevert(bytes(""));
        s.useTransfer(payable(address(w)));
        assertEq(address(w).balance, 0);
        assertEq(w.received(), 0);
    }

    function test_SendToSmartWalletReturnsFalse() public {
        Sender s = new Sender{value: 1 ether}();
        SmartWallet w = new SmartWallet();
        assertFalse(s.useSend(payable(address(w))));
        assertEq(address(w).balance, 0);
        assertEq(address(s).balance, 1 ether);
    }

    function test_CallToSmartWalletWorks() public {
        Sender s = new Sender{value: 1 ether}();
        SmartWallet w = new SmartWallet();
        s.useCall(address(w));
        assertEq(address(w).balance, 1 ether);
        assertEq(w.received(), 1 ether);
    }

    function test_LogOnlyWalletAcceptsTransfer() public {
        Sender s = new Sender{value: 1 ether}();
        LogWallet w = new LogWallet();
        s.useTransfer(payable(address(w)));
        assertEq(address(w).balance, 1 ether);
    }

    function test_AllThreeRunTheReceiver() public {
        Sender s = new Sender{value: 3 ether}();
        Refuser r = new Refuser();
        vm.expectRevert(bytes("no thanks"));
        s.useTransfer(payable(address(r)));
        assertFalse(s.useSend(payable(address(r))));
        vm.expectRevert(abi.encodeWithSelector(PayFailed.selector, address(r)));
        s.useCall(address(r));
    }

    // ---- push ----

    function test_PushPaysEveryoneWhenNobodyRefuses() public {
        address bob = makeAddr("bob");
        PushPayout p = new PushPayout{value: 3 ether}([alice, bob, carol]);
        p.payAll();
        assertEq(alice.balance, 1 ether);
        assertEq(bob.balance, 1 ether);
        assertEq(carol.balance, 1 ether);
    }

    function test_OneRefuserBlocksEveryone() public {
        Refuser r = new Refuser();
        PushPayout p = new PushPayout{value: 3 ether}([alice, address(r), carol]);
        for (uint256 tries; tries < 3; tries++) {
            vm.expectRevert(abi.encodeWithSelector(PayFailed.selector, address(r)));
            p.payAll();
        }
        // the payment to alice was undone with the rest
        assertEq(alice.balance, 0);
        assertEq(carol.balance, 0);
        assertEq(address(p).balance, 3 ether);
    }

    function test_IgnoringTheFlagLeavesMoneyBehind() public {
        Refuser r = new Refuser();
        SkipPayout p = new SkipPayout{value: 3 ether}([alice, address(r), carol]);
        p.payAll(); // no revert, nobody is told
        assertEq(alice.balance, 1 ether);
        assertEq(address(r).balance, 0);
        assertEq(carol.balance, 1 ether);
        assertEq(address(p).balance, 1 ether);
    }

    // ---- pull ----

    function test_PullRefuserOnlyHurtsItself() public {
        Refuser r = new Refuser();
        PullPayout p = new PullPayout();
        p.award{value: 1 ether}(alice);
        p.award{value: 1 ether}(address(r));
        p.award{value: 1 ether}(carol);
        assertEq(alice.balance, 0); // nothing sent yet
        assertEq(p.owed(alice), 1 ether);

        vm.prank(alice);
        p.withdraw();
        assertEq(alice.balance, 1 ether);
        assertEq(p.owed(alice), 0);

        vm.expectRevert(abi.encodeWithSelector(PayFailed.selector, address(r)));
        r.claim(p);
        assertEq(p.owed(address(r)), 1 ether); // the zero was undone

        vm.prank(carol);
        p.withdraw();
        assertEq(carol.balance, 1 ether);
    }

    // ---- uninvited Ether ----

    function test_SelfdestructPushesEtherPastAnyCode() public {
        Refuser r = new Refuser();
        new ForceSend{value: 1 wei}(payable(address(r)));
        assertEq(address(r).balance, 1 wei);
    }

    function test_OneWeiBreaksTheStrictCheck() public {
        StrictJar jar = new StrictJar();
        jar.deposit{value: 1 ether}();
        new ForceSend{value: 1 wei}(payable(address(jar)));
        assertEq(address(jar).balance, 1 ether + 1 wei);
        assertEq(jar.total(), 1 ether);
        vm.expectRevert(BooksOff.selector);
        jar.close();
    }

    function test_JarClosesWithoutTheExtraWei() public {
        StrictJar jar = new StrictJar();
        jar.deposit{value: 1 ether}();
        jar.close();
        assertEq(jar.total(), 0);
    }

    receive() external payable {}
}
