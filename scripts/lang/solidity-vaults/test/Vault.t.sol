// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {ERC4626} from "@openzeppelin/contracts/token/ERC20/extensions/ERC4626.sol";
import {SimpleVault} from "../src/SimpleVault.sol";
import {RoundUpVault} from "../src/RoundUpVault.sol";
import {OzVault, OffsetVault} from "../src/OzVaults.sol";

/// A test token with no decimals, so one unit is one token.
contract Token is ERC20("Token", "TKN") {
    function decimals() public pure override returns (uint8) {
        return 0;
    }

    function mint(address to, uint256 amount) external {
        _mint(to, amount);
    }
}

contract Base is Test {
    Token token = new Token();
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");
    address mallory = makeAddr("mallory");

    function fund(address who, address vault, uint256 amount) internal {
        token.mint(who, amount);
        vm.prank(who);
        token.approve(vault, type(uint256).max);
    }

    /// Tokens that reach the vault without minting shares.
    function gain(address vault, uint256 amount) internal {
        token.mint(vault, amount);
    }
}

contract WalkTest is Base {
    SimpleVault vault = new SimpleVault(token);

    function put(address who, uint256 amount) internal {
        fund(who, address(vault), amount);
        vm.prank(who);
        vault.deposit(amount);
    }

    function take(address who, uint256 n) internal {
        vm.prank(who);
        vault.redeem(n);
    }

    // The opening puzzle: the vault doubles, then Bob deposits 100.
    function test_bobBuysFewerShares() public {
        put(alice, 100);
        assertEq(vault.shares(alice), 100);
        gain(address(vault), 100);
        put(bob, 100);
        assertEq(vault.shares(bob), 50);
        assertEq(vault.totalShares(), 150);
        assertEq(vault.totalAssets(), 300);
    }

    // Two deposits, a gain, a redeem.
    function test_walk() public {
        put(alice, 100);
        assertEq(vault.shares(alice), 100);
        assertEq(vault.totalAssets(), 100);

        put(bob, 50);
        assertEq(vault.shares(bob), 50);
        assertEq(vault.totalShares(), 150);
        assertEq(vault.totalAssets(), 150);

        gain(address(vault), 30);
        assertEq(vault.totalShares(), 150);
        assertEq(vault.totalAssets(), 180);

        take(alice, 100);
        assertEq(token.balanceOf(alice), 120);
        assertEq(vault.totalShares(), 50);
        assertEq(vault.totalAssets(), 60);

        take(bob, 50);
        assertEq(token.balanceOf(bob), 60);
    }

    // Mallory: one token in, 100 sent straight in, then Bob deposits 100.
    function test_inflationAttack() public {
        put(mallory, 1);
        assertEq(vault.shares(mallory), 1);

        token.mint(mallory, 100);
        vm.prank(mallory);
        token.transfer(address(vault), 100);
        assertEq(vault.totalAssets(), 101);
        assertEq(vault.totalShares(), 1);

        put(bob, 100);
        assertEq(vault.shares(bob), 0);
        assertEq(vault.totalShares(), 1);
        assertEq(vault.totalAssets(), 201);

        take(mallory, 1);
        assertEq(token.balanceOf(mallory), 201); // put in 101
        assertEq(vault.totalAssets(), 0);
    }

    // Seeding: the deployer deposits first and leaves it there.
    function test_seededVault() public {
        put(alice, 1000);
        put(mallory, 1);
        gain(address(vault), 100);
        put(bob, 100);
        assertEq(vault.shares(bob), 90);
        take(mallory, 1);
        assertEq(token.balanceOf(mallory), 1); // put in 1 and sent 100
        take(bob, 90);
        assertEq(token.balanceOf(bob), 99);
    }
}

contract RoundingTest is Base {
    function test_roundUpVaultLeaks() public {
        RoundUpVault vault = new RoundUpVault(token);
        fund(alice, address(vault), 100);
        vm.prank(alice);
        vault.deposit(100);
        gain(address(vault), 900); // one share is now worth 10 tokens

        fund(mallory, address(vault), 1);
        vm.prank(mallory);
        vault.deposit(1);
        assertEq(vault.shares(mallory), 1);
        vm.prank(mallory);
        vault.redeem(1);
        assertEq(token.balanceOf(mallory), 9);
        assertEq(vault.totalAssets(), 992);

        // and again, with one token each time
        uint256[4] memory held = [uint256(17), 25, 33, 41];
        uint256[4] memory left = [uint256(984), 976, 968, 960];
        for (uint256 i; i < 4; i++) {
            vm.startPrank(mallory);
            vault.deposit(1);
            vault.redeem(1);
            vm.stopPrank();
            assertEq(token.balanceOf(mallory), held[i]);
            assertEq(vault.totalAssets(), left[i]);
        }
    }

    function test_roundDownVaultGivesNothing() public {
        SimpleVault vault = new SimpleVault(token);
        fund(alice, address(vault), 100);
        vm.prank(alice);
        vault.deposit(100);
        gain(address(vault), 900);

        fund(mallory, address(vault), 1);
        vm.prank(mallory);
        vault.deposit(1);
        assertEq(vault.shares(mallory), 0);
    }

    // The walk's state (180 tokens, 150 shares) in OpenZeppelin's vault.
    function setUpWalk() internal returns (OzVault vault) {
        vault = new OzVault(token);
        fund(alice, address(vault), 100);
        fund(bob, address(vault), 50);
        vm.prank(alice);
        vault.deposit(100, alice);
        vm.prank(bob);
        vault.deposit(50, bob);
        gain(address(vault), 30);
        assertEq(vault.totalAssets(), 180);
        assertEq(vault.totalSupply(), 150);
    }

    function test_fourRoundingDirections() public {
        OzVault vault = setUpWalk();
        assertEq(vault.previewDeposit(100), 83); // shares you get: down
        assertEq(vault.previewWithdraw(100), 84); // shares you pay: up
        assertEq(vault.previewRedeem(100), 119); // tokens you get: down
        assertEq(vault.previewMint(100), 120); // tokens you pay: up
    }

    // Each real call does what its preview said.
    function test_callsMatchPreviews() public {
        OzVault vault = setUpWalk();
        uint256 snap = vm.snapshotState();

        fund(mallory, address(vault), 1000);
        vm.prank(mallory);
        assertEq(vault.deposit(100, mallory), 83);
        vm.revertToState(snap);

        fund(mallory, address(vault), 1000);
        vm.prank(mallory);
        assertEq(vault.mint(100, mallory), 120);
        vm.revertToState(snap);

        vm.prank(alice);
        assertEq(vault.withdraw(100, alice, alice), 84);
        vm.revertToState(snap);

        vm.prank(alice);
        assertEq(vault.redeem(100, alice, alice), 119);
    }

    // The shares are themselves an ERC-20 token.
    function test_sharesAreTokens() public {
        OzVault vault = setUpWalk();
        vm.prank(alice);
        assertTrue(vault.transfer(bob, 10));
        assertEq(vault.balanceOf(bob), 60);
    }
}

/// The same attack against OpenZeppelin's vault.
contract DefenceTest is Base {
    function attack(ERC4626 vault, uint256 sent) internal returns (uint256 bobShares, uint256 malloryOut, uint256 bobOut) {
        fund(mallory, address(vault), 1 + sent);
        vm.startPrank(mallory);
        uint256 mine = vault.deposit(1, mallory);
        token.transfer(address(vault), sent);
        vm.stopPrank();

        fund(bob, address(vault), 100);
        vm.prank(bob);
        bobShares = vault.deposit(100, bob);

        vm.prank(mallory);
        malloryOut = vault.redeem(mine, mallory, mallory);
        vm.prank(bob);
        bobOut = vault.redeem(bobShares, bob, bob);
    }

    function test_offsetZero() public {
        (uint256 bobShares, uint256 malloryOut, uint256 bobOut) = attack(new OzVault(token), 100);
        assertEq(bobShares, 1);
        assertEq(malloryOut, 67); // put in 101: a loss of 34
        assertEq(bobOut, 67); // put in 100: a loss of 33
    }

    // Offset zero does not always save Bob: a bigger donation still zeroes him,
    // but the attacker pays more than Bob loses... and gets little of it back.
    function test_offsetZeroBiggerDonation() public {
        (uint256 bobShares, uint256 malloryOut,) = attack(new OzVault(token), 200);
        assertEq(bobShares, 0);
        assertEq(malloryOut, 151); // put in 201: a loss of 50
    }

    function test_offsetThree() public {
        (uint256 bobShares, uint256 malloryOut, uint256 bobOut) = attack(new OffsetVault(token), 100);
        assertEq(bobShares, 1960);
        assertEq(malloryOut, 51); // put in 101: a loss of 50
        assertEq(bobOut, 99); // put in 100
    }

    function test_offsetStartsAtAThousandSharesPerToken() public {
        OffsetVault vault = new OffsetVault(token);
        assertEq(vault.previewDeposit(1), 1000);
    }
}
