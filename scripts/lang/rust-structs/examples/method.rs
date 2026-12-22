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
    fn can_pay(&self, cost: u64) -> bool {
        self.balance >= cost
    }
}
// [end]

fn main() {
    let w = wallet("Ana", 50);
    // [call]
    println!("{}", w.can_pay(20));
    // [end]
    println!("{}", w.owner);
}
