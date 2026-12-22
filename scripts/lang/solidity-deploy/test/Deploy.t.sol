// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test} from "forge-std/Test.sol";
import {Shop, Factory} from "../src/Shop.sol";
import {Door, Walker, Sneak} from "../src/Door.sol";

/// Records what it looks like from inside its own constructor.
contract Probe {
    uint256 public sizeInConstructor;

    constructor() {
        sizeInConstructor = address(this).code.length;
    }
}

contract DeployTest is Test {
    address alice = makeAddr("alice");
    Factory factory = new Factory();
    Door door = new Door();

    // The constructor runs once; only the runtime code is stored.
    function test_OnlyRuntimeCodeIsStored() public {
        vm.prank(alice);
        Shop shop = new Shop(100);
        assertEq(shop.owner(), alice);
        assertEq(shop.total(), 1334);

        bytes memory creation = vm.getCode("Shop.sol:Shop");
        bytes memory template = vm.getDeployedCode("Shop.sol:Shop");
        assertEq(address(shop).code.length, template.length);
        assertLt(template.length, creation.length);
        // The sizes the cards draw: 440 bytes of setup, 615 bytes of code, then one 32-byte argument.
        assertEq(creation.length, 440 + 615);
        assertEq(template.length, 615);
        assertEq(abi.encodePacked(creation, abi.encode(uint256(100))).length, 1087);
        for (uint256 i = 0; i < template.length; i++) {
            assertEq(creation[440 + i], template[i]);
        }
        // The runtime code travels inside the creation code.
        assertTrue(vm.contains(vm.toString(creation), _strip0x(vm.toString(template))));
        // The constructor's error message is in the creation code, not in the stored code.
        assertTrue(vm.contains(vm.toString(creation), _strip0x(vm.toString(bytes("no price")))));
        assertFalse(vm.contains(vm.toString(address(shop).code), _strip0x(vm.toString(bytes("no price")))));
    }

    function test_ConstructorRevertLeavesNothing() public {
        address next = vm.computeCreateAddress(address(this), vm.getNonce(address(this)));
        vm.expectRevert(bytes("no price"));
        new Shop(0);
        assertEq(next.code.length, 0);
    }

    // Constants are in the code at compile time; immutables are written in at deploy time.
    function test_ConstantAtCompileImmutableAtDeploy() public {
        Shop a = new Shop(100);
        Shop b = new Shop(200);
        string memory template = vm.toString(vm.getDeployedCode("Shop.sol:Shop"));
        string memory codeA = vm.toString(address(a).code);
        string memory codeB = vm.toString(address(b).code);

        // FEE (1234 = 0x04d2) is already in the compiled template.
        assertTrue(vm.contains(template, "6104d2"));
        // The price is not: the template holds a blank that each deploy fills.
        string memory word100 = _strip0x(vm.toString(bytes32(uint256(100))));
        string memory word200 = _strip0x(vm.toString(bytes32(uint256(200))));
        assertFalse(vm.contains(template, word100));
        assertTrue(vm.contains(codeA, word100));
        assertTrue(vm.contains(codeB, word200));
        assertEq(vm.replace(codeA, word100, word200), codeB);
        // Storage holds the owner and nothing else: no slot for the price.
        assertEq(vm.load(address(a), bytes32(0)), bytes32(uint256(uint160(address(this)))));
        assertEq(vm.load(address(a), bytes32(uint256(1))), bytes32(0));
        assertEq(a.price(), 100);
        assertEq(b.price(), 200);
    }

    // CREATE: deployer address and nonce decide the address.
    function test_CreateAddressFromDeployerAndNonce() public {
        uint64 n = vm.getNonce(address(factory));
        address first = vm.computeCreateAddress(address(factory), n);
        address second = vm.computeCreateAddress(address(factory), n + 1);
        assertEq(first.code.length, 0);

        assertEq(address(factory.open(100)), first);
        assertEq(address(factory.open(100)), second);
        assertTrue(first != second);
        assertEq(Shop(first).owner(), address(factory));
    }

    // CREATE2: deployer, salt and the hash of creation code plus arguments.
    function test_SaltedAddressKnownInAdvance() public {
        bytes32 salt = bytes32(uint256(7));
        address predicted = factory.predict(salt, 100);
        bytes32 codeHash = keccak256(abi.encodePacked(type(Shop).creationCode, abi.encode(uint256(100))));
        assertEq(predicted, vm.computeCreate2Address(salt, codeHash, address(factory)));
        assertEq(predicted.code.length, 0);

        // Another deploy in between moves the nonce, not the salted address.
        factory.open(5);
        assertEq(address(factory.openAt(salt, 100)), predicted);
        assertGt(predicted.code.length, 0);
        assertEq(Shop(predicted).owner(), address(factory));

        assertTrue(factory.predict(bytes32(uint256(8)), 100) != predicted);
        assertTrue(factory.predict(salt, 101) != predicted);
    }

    function test_SameSaltTwiceFails() public {
        bytes32 salt = bytes32(uint256(7));
        factory.openAt(salt, 100);
        vm.expectRevert();
        factory.openAt(salt, 100);
    }

    function test_NoCodeDuringConstructor() public {
        Probe p = new Probe();
        assertEq(p.sizeInConstructor(), 0);
        assertGt(address(p).code.length, 0);
    }

    function test_PlainAccountEnters() public {
        vm.prank(alice);
        door.enter();
        assertEq(door.guests(), 1);
    }

    function test_WalkerIsStopped() public {
        Walker w = new Walker();
        vm.expectRevert(bytes("no contracts"));
        w.walk(door);
        assertEq(door.guests(), 0);
    }

    function test_SneakGetsIn() public {
        Sneak s = new Sneak(door);
        assertEq(door.guests(), 1);
        assertGt(address(s).code.length, 0);
    }

    function _strip0x(string memory s) internal pure returns (string memory) {
        return vm.replace(s, "0x", "");
    }
}
