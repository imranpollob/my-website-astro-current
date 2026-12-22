// SPDX-License-Identifier: MIT
pragma solidity 0.8.39;

error PayFailed(address to);
error BooksOff();

// three ways to send Ether
contract Sender {
    constructor() payable {}

    function useTransfer(address payable to) external {
        // show:transfer
        to.transfer(1 ether);
        // end:transfer
    }

    function useSend(address payable to) external returns (bool) {
        // show:send
        bool ok = to.send(1 ether);
        // end:send
        return ok;
    }

    function useCall(address to) external {
        // show:call
        (bool ok,) = to.call{value: 1 ether}("");
        if (!ok) revert PayFailed(to);
        // end:call
    }
}

// a smart contract wallet that keeps a total
contract SmartWallet {
    uint256 public received;

    // show:wallet
    receive() external payable {
        received += msg.value;
    }
    // end:wallet
}

// a wallet that only writes a log fits in the small allowance
contract LogWallet {
    event Got(uint256 amount);

    receive() external payable {
        emit Got(msg.value);
    }
}

// a receiver that rejects any Ether
contract Refuser {
    // show:refuser
    receive() external payable {
        revert("no thanks");
    }
    // end:refuser

    function claim(PullPayout pay) external {
        pay.withdraw();
    }
}

// pushes money to every winner in one transaction
contract PushPayout {
    address[3] public winners;

    constructor(address[3] memory w) payable {
        winners = w;
    }

    // show:push
    function payAll() external {
        for (uint256 i; i < 3; i++) {
            address to = winners[i];
            (bool ok,) =
                to.call{value: 1 ether}("");
            if (!ok) revert PayFailed(to);
        }
    }
    // end:push
}

// the wrong fix: ignore the flag and carry on
contract SkipPayout {
    address[3] public winners;

    constructor(address[3] memory w) payable {
        winners = w;
    }

    function payAll() external {
        for (uint256 i; i < 3; i++) {
            address to = winners[i];
            // show:skip
            to.call{value: 1 ether}("");
            // end:skip
        }
    }
}

// writes down what each winner is owed; each one collects
contract PullPayout {
    // show:ledger
    mapping(address => uint256) public owed;

    function award(address who)
        external payable
    {
        owed[who] += msg.value;
    }
    // end:ledger

    // show:withdraw
    function withdraw() external {
        address to = msg.sender;
        uint256 amount = owed[to];
        owed[to] = 0;
        (bool ok,) =
            to.call{value: amount}("");
        if (!ok) revert PayFailed(to);
    }
    // end:withdraw
}

// trusts the balance to match its own books (a mistake)
contract StrictJar {
    uint256 public total;

    function deposit() external payable {
        total += msg.value;
    }

    // show:strict
    function close() external {
        if (address(this).balance != total) {
            revert BooksOff();
        }
        uint256 amount = total;
        total = 0;
        // ... pay amount out
        // end:strict
        (bool ok,) = msg.sender.call{value: amount}("");
        if (!ok) revert PayFailed(msg.sender);
    }
}

// sends its whole balance by self destructing
contract ForceSend {
    // show:force
    constructor(address payable to) payable {
        selfdestruct(to);
    }
    // end:force
}
