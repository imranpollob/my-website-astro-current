struct Wallet {
    owner: String,
    balance: u64,
}

fn wallet(owner: &str, balance: u64) -> Wallet {
    Wallet {
        owner: owner.to_string(),
        balance,
    }
}

// [card]
impl Wallet {
    fn close(self) -> u64 {
        self.balance
    }
}
// [end]

fn main() {
    let w = wallet("Ana", 50);
    println!("{}", w.owner);
    // [call]
    let cash = w.close();
    println!("{cash}");
    // [end]
}
