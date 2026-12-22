// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console} from "forge-std/Test.sol";
import {Vm} from "forge-std/Vm.sol";
import {Airdrop} from "../src/Airdrop.sol";
import {Steps} from "../src/Steps.sol";
import {Slots} from "../src/Slots.sol";
import {Club} from "../src/Club.sol";
import {Shop} from "../src/Shop.sol";
import {Fees} from "../src/Fees.sol";

/// The five fields forge 1.4.1 returns (the newer forge-std struct has more).
interface IGas {
    struct G {
        uint64 limit;
        uint64 used;
        uint64 memoryUsed;
        int64 refunded;
        uint64 left;
    }

    function lastCallGas() external view returns (G memory);
}

contract Refuses {
    function fail() external pure {
        revert("no");
    }
}

/// `isolate = true` (foundry.toml): every call below is its own transaction.
contract GasTest is Test {
    function lastGas() internal view returns (IGas.G memory) {
        return IGas(address(vm)).lastCallGas();
    }

    function users(uint256 n) internal pure returns (address[] memory u) {
        u = new address[](n);
        for (uint256 i; i < n; i++) {
            u[i] = address(uint160(0x1000 + i));
        }
    }

    function testOutOfGasUndoesEveryWrite() public {
        Airdrop a = new Airdrop();
        address[] memory u = users(3);
        (bool ok,) = address(a).call{gas: 55_000}(abi.encodeCall(a.drop, (u)));
        assertFalse(ok);
        assertEq(a.points(u[0]), 0);
        assertEq(a.points(u[1]), 0);
        assertEq(a.points(u[2]), 0);
        // with enough gas the same call works
        a.drop(u);
        assertEq(a.points(u[2]), 100);
    }

    function spent(address to, bytes memory data) internal returns (uint256 used) {
        uint256 before = gasleft();
        (bool ok,) = to.call{gas: 55_000}(data);
        used = before - gasleft();
        assertFalse(ok);
    }

    /// forge-config: default.isolate = false
    function testOutOfGasKeepsAllARevertGivesBack() public {
        Airdrop a = new Airdrop();
        uint256 dry = spent(address(a), abi.encodeCall(a.drop, (users(3))));
        assertGe(dry, 55_000); // the whole allowance is gone

        Refuses r = new Refuses();
        uint256 refused = spent(address(r), abi.encodeCall(r.fail, ()));
        assertLt(refused, 10_000); // only what ran; the rest came back
    }

    function testFirstTouchCostsMore() public {
        Steps s = new Steps();
        vm.recordLogs();
        s.deposit(10);
        Vm.Log[] memory l = vm.getRecordedLogs();
        (uint256 math, uint256 cold, uint256 write, uint256 warm) =
            abi.decode(l[0].data, (uint256, uint256, uint256, uint256));
        console.log("steps", math, cold);
        console.log("steps", write, warm);
        assertEq(s.total(), 65); // 40 + (10 * 2 + 5)
        assertEq(s.last(), 65);
        assertGt(cold, warm * 10);
        assertGt(write, cold);
        assertLt(math, cold);
    }

    function testClearingRefundIsCapped() public {
        Slots t = new Slots();
        t.set(50, 1);
        t.set(50, 2);
        uint256 change = lastGas().used;
        assertEq(lastGas().refunded, 0);
        t.set(50, 0);
        IGas.G memory g = lastGas();
        assertLt(g.used, change); // clearing is cheaper than changing
        uint256 back = uint256(int256(g.refunded));
        // 50 cleared slots would earn far more, but the refund stops at one fifth
        assertEq(back, (g.used + back) / 5);
        console.log("refund", change, g.used);
        console.log("refund-back", back);
    }

    function testGrowingLoopStopsFitting() public {
        Club c = new Club();
        for (uint160 i = 1; i <= 3; i++) {
            c.join(address(i));
        }
        (bool ok,) = address(c).call{gas: 600_000}(abi.encodeCall(c.reward, ()));
        assertTrue(ok);
        for (uint160 i = 4; i <= 30; i++) {
            c.join(address(i));
        }
        (ok,) = address(c).call{gas: 600_000}(abi.encodeCall(c.reward, ()));
        assertFalse(ok);
        assertEq(c.points(address(1)), 1); // the failed run added nothing
    }

    function testFewerStorageTripsSameResult() public {
        uint256[] memory xs = new uint256[](100);
        for (uint256 i; i < 100; i++) {
            xs[i] = i + 1;
        }
        Shop a = new Shop();
        Shop b = new Shop();
        a.slow(xs);
        uint256 slow = lastGas().used;
        b.fast(xs);
        uint256 fast = lastGas().used;
        assertEq(a.total(), b.total());
        assertEq(a.total(), 1 + 5050 * 3);
        assertLt(fast, slow);
        console.log("shop", slow, fast);
    }

    function testConstantAndImmutableSkipStorage() public {
        Fees f = new Fees();
        vm.recordLogs();
        f.readAll();
        Vm.Log[] memory l = vm.getRecordedLogs();
        (uint256 stored, uint256 immut, uint256 fixedValue) = abi.decode(l[0].data, (uint256, uint256, uint256));
        console.log("fees", stored, immut);
        console.log("fees-fixed", fixedValue);
        assertGt(stored, immut * 100);
        assertEq(immut, fixedValue);
    }
}
