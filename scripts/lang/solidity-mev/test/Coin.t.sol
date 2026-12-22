// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

import {Test, console2} from "forge-std/Test.sol";
import {Coin, CoinBot} from "../src/Coin.sol";

contract CoinTest is Test {
    function testBotNeverLoses() public {
        Coin coin = new Coin{value: 100 ether}();
        CoinBot bot = new CoinBot();
        vm.deal(address(bot), 1 ether);

        uint256 wins;
        string memory trail;
        for (uint256 i; i < 20; ++i) {
            vm.prevrandao(keccak256(abi.encode(i)));
            uint256 before = address(bot).balance;
            bot.play(coin);
            assertGe(address(bot).balance, before);
            bool won = address(bot).balance > before;
            if (won) ++wins;
            trail = string.concat(trail, won ? "W" : "S");
        }
        assertGt(wins, 0);
        assertEq(address(bot).balance, 1 ether + wins * 1 ether);
        console2.log("blocks tried: 20, bot wins", wins);
        console2.log("trail", trail);
    }
}
