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

impl Wallet {
    fn can_pay(&self, cost: u64) -> bool {
        self.balance >= cost
    }
}

fn main() {
    let w = wallet("Ana", 50);
    // [card]
    let a = w.can_pay(20);
    let b = Wallet::can_pay(&w, 20);
    println!("{a} {b} {}", w.balance);
    // [end]
    println!("{}", w.owner);
}
