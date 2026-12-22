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
    fn deposit(&mut self, amount: u64) {
        self.balance += amount;
    }
}
// [end]

fn main() {
    // [call]
    let mut w = wallet("Ana", 50);
    w.deposit(30);
    println!("{}", w.balance);
    // [end]
    println!("{}", w.owner);
}
