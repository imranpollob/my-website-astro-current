// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, Vm, console} from "forge-std/Test.sol";
import {Identity} from "../src/Identity.sol";
import {IdentityRegistry} from "../src/IdentityRegistry.sol";
import {Compliance} from "../src/Compliance.sol";
import {FundToken} from "../src/FundToken.sol";
import {LeakyToken} from "../src/LeakyToken.sol";

contract FundTokenTest is Test {
    uint256 constant KYC = 1;
    uint256 constant ACCREDITED = 2;
    uint256 constant CAP = 100;

    IdentityRegistry reg;
    Compliance rules;
    FundToken fund;
    Vm.Wallet issuer;
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");
    address mallory = makeAddr("mallory");
    address carol = makeAddr("carol");
    Identity aliceId;
    Identity bobId;

    function setUp() public {
        issuer = vm.createWallet("kyc provider");
        reg = new IdentityRegistry();
        reg.addClaimTopic(KYC);
        reg.addClaimTopic(ACCREDITED);
        reg.addTrustedIssuer(KYC, issuer.addr);
        reg.addTrustedIssuer(ACCREDITED, issuer.addr);
        rules = new Compliance(reg, CAP);
        fund = new FundToken(reg, rules);
        reg.addAgent(address(fund));
        aliceId = _investor(alice);
        bobId = _investor(bob);
        fund.mint(alice, 100);
        fund.mint(bob, 50);
    }

    function _sign(Vm.Wallet memory w, Identity id, uint256 topic) internal returns (bytes memory) {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(w.privateKey, reg.claimDigest(id, topic));
        return abi.encodePacked(r, s, v);
    }

    function _claim(Identity id, uint256 topic) internal {
        id.addClaim(topic, issuer.addr, _sign(issuer, id, topic));
    }

    function _identity(address wallet) internal returns (Identity id) {
        id = new Identity(address(this));
        id.addKey(wallet);
    }

    function _investor(address wallet) internal returns (Identity id) {
        id = _identity(wallet);
        _claim(id, KYC);
        _claim(id, ACCREDITED);
        reg.registerIdentity(wallet, id);
    }

    function _fill() internal {
        for (uint256 i = rules.investorCount(); i < CAP; i++) {
            address w = address(uint160(0x1000 + i));
            _investor(w);
            fund.mint(w, 1);
        }
        assertEq(rules.investorCount(), CAP);
    }

    // ---------- who may receive ----------
    function test_verifiedReceives() public {
        assertTrue(reg.isVerified(bob));
        vm.prank(alice);
        fund.transfer(bob, 10);
        assertEq(fund.balanceOf(alice), 90);
        assertEq(fund.balanceOf(bob), 60);
        console.log("walk.alice_before", uint256(100));
        console.log("walk.sent", uint256(10));
        console.log("walk.alice_after", fund.balanceOf(alice));
        console.log("walk.bob_before", uint256(50));
        console.log("walk.bob_after", fund.balanceOf(bob));
    }

    function test_unverifiedRefusedOnBothDoors() public {
        assertFalse(reg.isVerified(mallory));
        vm.prank(alice);
        fund.transfer(bob, 10); // the walk: Bob first, then Mallory
        vm.prank(alice);
        vm.expectRevert(FundToken.NotVerified.selector);
        fund.transfer(mallory, 10);
        vm.prank(alice);
        fund.approve(address(this), 10);
        vm.expectRevert(FundToken.NotVerified.selector);
        fund.transferFrom(alice, mallory, 10);
        assertEq(fund.balanceOf(mallory), 0);
        assertEq(fund.balanceOf(alice), 90);
        console.log("refused.alice_after", fund.balanceOf(alice));
        console.log("refused.mallory_after", fund.balanceOf(mallory));
    }

    function test_claimsNeedATrustedSignerForThisIdentity() public {
        Identity fake = _identity(mallory);
        reg.registerIdentity(mallory, fake);
        assertFalse(reg.isVerified(mallory)); // no claims

        Vm.Wallet memory self = vm.createWallet("mallory signs");
        fake.addClaim(KYC, self.addr, _sign(self, fake, KYC));
        fake.addClaim(ACCREDITED, self.addr, _sign(self, fake, ACCREDITED));
        assertFalse(reg.isVerified(mallory)); // signer not trusted

        (address i1, bytes memory s1) = aliceId.claim(KYC);
        (address i2, bytes memory s2) = aliceId.claim(ACCREDITED);
        fake.addClaim(KYC, i1, s1);
        fake.addClaim(ACCREDITED, i2, s2);
        assertFalse(reg.isVerified(mallory)); // Alice's signature does not fit another identity

        fake.addClaim(KYC, issuer.addr, _sign(issuer, fake, KYC));
        assertFalse(reg.isVerified(mallory)); // one topic of two is not enough
    }

    function test_revokedCannotReceiveButCanStillSend() public {
        vm.prank(issuer.addr);
        reg.revoke(aliceId, KYC);
        assertFalse(reg.isVerified(alice));
        vm.prank(bob);
        vm.expectRevert(FundToken.NotVerified.selector);
        fund.transfer(alice, 1);
        vm.prank(alice);
        fund.transfer(bob, 100); // only the receiver's claims are checked
        assertEq(fund.balanceOf(alice), 0);
    }

    // ---------- offering rules ----------
    function test_holderCap() public {
        _fill();
        address dan = makeAddr("dan");
        _investor(dan);
        vm.prank(alice);
        vm.expectRevert(FundToken.RulesRefuse.selector);
        fund.transfer(dan, 1); // a new investor, and every seat is taken
        assertTrue(reg.isVerified(dan));

        vm.prank(alice);
        fund.transfer(bob, 1); // an existing investor takes no new seat

        address alice2 = makeAddr("alice second wallet");
        aliceId.addKey(alice2);
        reg.registerIdentity(alice2, aliceId);
        vm.prank(alice);
        fund.transfer(alice2, 5);
        assertEq(rules.investorCount(), CAP); // counts people, not wallets

        console.log("cap.seats", CAP);
        console.log("cap.refused_investor", CAP + 1);

        vm.prank(bob);
        fund.transfer(dan, 51); // Bob sells out: his seat changes hands
        assertEq(rules.investorCount(), CAP);
        assertEq(fund.balanceOf(dan), 51);
    }

    function test_countDropsWhenSomeoneLeaves() public {
        assertEq(rules.investorCount(), 2);
        vm.prank(bob);
        fund.transfer(alice, 50);
        assertEq(rules.investorCount(), 1);
    }

    // ---------- the agent ----------
    function test_partialAndFullFreeze() public {
        fund.freezePartialTokens(bob, 20);
        vm.prank(bob);
        vm.expectRevert(FundToken.NotEnoughFree.selector);
        fund.transfer(alice, 40);
        vm.prank(bob);
        fund.transfer(alice, 30);
        assertEq(fund.balanceOf(bob), 20);
        console.log("freeze.balance", uint256(50));
        console.log("freeze.frozen", uint256(20));
        console.log("freeze.refused", uint256(40));
        console.log("freeze.allowed", uint256(30));

        fund.setAddressFrozen(bob, true);
        vm.prank(alice);
        vm.expectRevert(FundToken.Frozen.selector);
        fund.transfer(bob, 1); // cannot receive
        vm.prank(bob);
        vm.expectRevert(FundToken.Frozen.selector);
        fund.transfer(alice, 0); // cannot send
    }

    function test_pauseStopsEveryone() public {
        fund.setPaused(true);
        vm.prank(alice);
        vm.expectRevert(FundToken.Paused.selector);
        fund.transfer(bob, 1);
    }

    function test_precheckCanGoStale() public {
        assertTrue(fund.wouldPass(alice, bob, 10));
        fund.setAddressFrozen(bob, true); // lands before Alice's transfer
        vm.prank(alice);
        vm.expectRevert(FundToken.Frozen.selector);
        fund.transfer(bob, 10);
        assertFalse(fund.wouldPass(alice, bob, 10));
    }

    function test_forcedTransferSkipsTheRulesButNotTheReceiverCheck() public {
        _fill();
        _investor(carol);
        vm.prank(alice);
        vm.expectRevert(FundToken.RulesRefuse.selector);
        fund.transfer(carol, 10);
        fund.setAddressFrozen(alice, true);
        fund.forcedTransfer(alice, carol, 10); // frozen and over the cap: it still moves
        assertEq(fund.balanceOf(carol), 10);
        assertEq(rules.investorCount(), CAP + 1);
        console.log("forced.investors_after", rules.investorCount());
        vm.expectRevert(FundToken.NotVerified.selector);
        fund.forcedTransfer(alice, mallory, 1);
        vm.prank(mallory);
        vm.expectRevert(bytes("not an agent"));
        fund.forcedTransfer(alice, bob, 1);
    }

    function test_recovery() public {
        _fill();
        fund.freezePartialTokens(bob, 20);
        address fresh = makeAddr("bob new wallet");
        vm.expectRevert(bytes("not this investor's wallet"));
        fund.recoveryAddress(bob, fresh, bobId); // the identity does not list it yet
        bobId.addKey(fresh);
        fund.recoveryAddress(bob, fresh, bobId);
        assertEq(fund.balanceOf(bob), 0);
        assertEq(fund.balanceOf(fresh), 50);
        assertEq(fund.frozenTokens(fresh), 20);
        assertEq(rules.investorCount(), CAP); // the same person, so no new seat
        assertFalse(reg.isVerified(bob)); // the old wallet is off the register
        assertTrue(reg.isVerified(fresh));
        console.log("recover.balance", fund.balanceOf(fresh));
        console.log("recover.frozen", fund.frozenTokens(fresh));
        console.log("recover.old_balance", fund.balanceOf(bob));
    }

    // ---------- the mistake ----------
    function test_checkingOnlyTransferLeaks() public {
        LeakyToken leaky = new LeakyToken(reg);
        vm.expectRevert(bytes("not verified"));
        leaky.transfer(mallory, 10);
        leaky.approve(address(this), 10);
        leaky.transferFrom(address(this), mallory, 10);
        assertEq(leaky.balanceOf(mallory), 10);
        console.log("leak.mallory_got", leaky.balanceOf(mallory));
    }
}
