// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {IERC1271} from "@openzeppelin/contracts/interfaces/IERC1271.sol";
import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import {MessageHashUtils} from "@openzeppelin/contracts/utils/cryptography/MessageHashUtils.sol";
import {ERC7739Utils} from "@openzeppelin/contracts/utils/cryptography/draft-ERC7739Utils.sol";
import {Strings} from "@openzeppelin/contracts/utils/Strings.sol";
import {PlainWallet} from "../src/PlainWallet.sol";
import {BoundWallet} from "../src/BoundWallet.sol";
import {Backend} from "../src/Backend.sol";

contract ContractSignaturesTest is Test {
    bytes4 constant MAGIC = 0x1626ba7e;
    bytes4 constant NO = 0xffffffff;
    string constant ORDER_TYPE = "Order(uint256 id)";
    string constant SITE = "app.example";
    string constant NONCE = "32891756";
    string constant APP_NAME = "OrderApp";
    uint256 constant CHAIN = 1;
    uint256 constant ORDER_ID = 42;

    Backend backend;
    address alice; // an ordinary account
    uint256 aliceKey;
    address owner; // the key that owns Alice's smart wallet
    uint256 ownerKey;
    address bob; // the key that owns both of Bob's accounts
    uint256 bobKey;

    function setUp() public {
        vm.chainId(CHAIN);
        backend = new Backend();
        (alice, aliceKey) = makeAddrAndKey("alice");
        (owner, ownerKey) = makeAddrAndKey("alice-wallet-owner");
        (bob, bobKey) = makeAddrAndKey("bob");
    }

    // ---------- helpers ----------

    // A Sign-In with Ethereum message (ERC-4361), hashed with the ERC-191 prefix.
    function signIn(address account) internal pure returns (bytes32) {
        bytes memory message = abi.encodePacked(
            SITE,
            " wants you to sign in with your Ethereum account:\n",
            Strings.toChecksumHexString(account),
            "\n\n\nURI: https://",
            SITE,
            "/login\nVersion: 1\nChain ID: ",
            Strings.toString(CHAIN),
            "\nNonce: ",
            NONCE,
            "\nIssued At: 2027-01-14T06:00:00Z"
        );
        return MessageHashUtils.toEthSignedMessageHash(message);
    }

    function sign(uint256 key, bytes32 hash) internal pure returns (bytes memory) {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, hash);
        return abi.encodePacked(r, s, v);
    }

    // An app's typed message that names no account: "order 42".
    function appSeparator() internal pure returns (bytes32) {
        return keccak256(
            abi.encode(
                keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
                keccak256(bytes(APP_NAME)),
                keccak256("1"),
                CHAIN,
                address(0xA99)
            )
        );
    }

    function orderStruct(uint256 id) internal pure returns (bytes32) {
        return keccak256(abi.encode(keccak256(bytes(ORDER_TYPE)), id));
    }

    function orderHash(uint256 id) internal pure returns (bytes32) {
        return MessageHashUtils.toTypedDataHash(appSeparator(), orderStruct(id));
    }

    // What the owner key signs for a BoundWallet: the order nested with the wallet's own domain.
    function nestedOrder(BoundWallet wallet, uint256 id) external view returns (bytes32) {
        return MessageHashUtils.toTypedDataHash(appSeparator(), this.typedDataSign(ORDER_TYPE, orderStruct(id), wallet));
    }

    function typedDataSign(string calldata descr, bytes32 contents, BoundWallet wallet)
        external
        view
        returns (bytes32)
    {
        (, string memory name, string memory version, uint256 chainId, address where, bytes32 salt,) =
            wallet.eip712Domain();
        bytes memory domain = abi.encode(keccak256(bytes(name)), keccak256(bytes(version)), chainId, where, salt);
        return ERC7739Utils.typedDataSignStructHash(descr, contents, domain);
    }

    function wrapOrder(bytes memory sig, uint256 id) internal pure returns (bytes memory) {
        return ERC7739Utils.encodeTypedDataSig(sig, appSeparator(), orderStruct(id), ORDER_TYPE);
    }

    // ---------- sign-in ----------

    function testOrdinaryAccountSignsIn() public view {
        bytes32 hash = signIn(alice);
        bytes memory sig = sign(aliceKey, hash);
        assertEq(alice.code.length, 0);
        assertTrue(backend.recoverOnly(alice, hash, sig));
        assertTrue(backend.either(alice, hash, sig));
    }

    function testWalletSignInNeedsERC1271() public {
        PlainWallet wallet = new PlainWallet(owner);
        bytes32 hash = signIn(address(wallet));
        bytes memory sig = sign(ownerKey, hash);
        assertGt(address(wallet).code.length, 0);

        // Recover finds the owner key, which is not the wallet's address.
        address who = ECDSA.recover(hash, sig);
        assertEq(who, owner);
        assertTrue(who != address(wallet));
        assertFalse(backend.recoverOnly(address(wallet), hash, sig));

        // Asking the wallet works. The magic value is the function's own selector.
        assertEq(wallet.isValidSignature(hash, sig), MAGIC);
        assertEq(MAGIC, IERC1271.isValidSignature.selector);
        assertEq(MAGIC, bytes4(keccak256("isValidSignature(bytes32,bytes)")));
        assertTrue(backend.either(address(wallet), hash, sig));

        // A stranger's key gets a no.
        bytes memory wrong = sign(aliceKey, hash);
        assertEq(wallet.isValidSignature(hash, wrong), NO);
        assertFalse(backend.either(address(wallet), hash, wrong));

        console.log("site", SITE);
        console.log("nonce", NONCE);
        console.log("chain", CHAIN);
        console.log("appname", APP_NAME);
        console.log("orderid", ORDER_ID);
        console.log("wallet", address(wallet));
        console.log("ownerkey", who);
        console.log("signin", vm.toString(hash));
        console.log("sigstart", vm.toString(bytes32(sig)));
        console.log("magic", vm.toString(abi.encodePacked(wallet.isValidSignature(hash, sig))));
        console.log("refusal", vm.toString(abi.encodePacked(wallet.isValidSignature(hash, wrong))));
    }

    function testRotatingTheOwnerTurnsYesIntoNo() public {
        PlainWallet wallet = new PlainWallet(owner);
        bytes32 hash = signIn(address(wallet));
        bytes memory sig = sign(ownerKey, hash);
        assertTrue(backend.either(address(wallet), hash, sig));
        vm.prank(owner);
        wallet.rotate(makeAddr("new-phone-key"));
        assertFalse(backend.either(address(wallet), hash, sig));
        console.log("rotation yes-then-no");
    }

    // ---------- replay across accounts ----------

    function testOneSignaturePassesOnTwoPlainWallets() public {
        vm.startPrank(bob);
        PlainWallet shop = new PlainWallet(bob);
        PlainWallet savings = new PlainWallet(bob);
        vm.stopPrank();
        bytes32 hash = orderHash(ORDER_ID);
        bytes memory sig = sign(bobKey, hash); // signed once, meant for the shop
        assertEq(shop.isValidSignature(hash, sig), MAGIC);
        assertEq(savings.isValidSignature(hash, sig), MAGIC);
        console.log("shop", address(shop));
        console.log("savings", address(savings));
        console.log("order", vm.toString(hash));
        console.log("replay plain: shop yes, savings yes");
    }

    function testBoundWalletsRefuseTheReplay() public {
        vm.startPrank(bob);
        BoundWallet shop = new BoundWallet(bob);
        BoundWallet savings = new BoundWallet(bob);
        vm.stopPrank();
        bytes32 hash = orderHash(ORDER_ID);
        bytes32 forShop = this.nestedOrder(shop, ORDER_ID);
        bytes32 forSavings = this.nestedOrder(savings, ORDER_ID);
        assertTrue(forShop != forSavings && forShop != hash);
        bytes memory sig = wrapOrder(sign(bobKey, forShop), ORDER_ID);
        assertEq(shop.isValidSignature(hash, sig), MAGIC);
        assertEq(savings.isValidSignature(hash, sig), NO);
        assertTrue(backend.either(address(shop), hash, sig));
        assertFalse(backend.either(address(savings), hash, sig));

        // The chain id is bound too.
        vm.chainId(10);
        assertEq(shop.isValidSignature(hash, sig), NO);

        (, string memory boundName,,,,,) = shop.eip712Domain();
        console.log("boundname", boundName);
        console.log("boundshopaddr", address(shop));
        console.log("boundsavingsaddr", address(savings));
        console.log("boundshop", vm.toString(forShop));
        console.log("boundsavings", vm.toString(forSavings));
        console.log("replay bound: shop yes, savings no");
    }

    function testBoundWalletStillSignsIn() public {
        BoundWallet wallet = new BoundWallet(owner);
        bytes32 hash = signIn(address(wallet));
        (, string memory name, string memory version, uint256 chainId, address where,,) = wallet.eip712Domain();
        bytes32 domain = keccak256(
            abi.encode(
                keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
                keccak256(bytes(name)),
                keccak256(bytes(version)),
                chainId,
                where
            )
        );
        bytes32 nested = MessageHashUtils.toTypedDataHash(domain, ERC7739Utils.personalSignStructHash(hash));
        assertTrue(backend.either(address(wallet), hash, sign(ownerKey, nested)));
        // The signature an ordinary wallet app would give, over the bare sign-in hash, is refused.
        assertFalse(backend.either(address(wallet), hash, sign(ownerKey, hash)));
    }
}
