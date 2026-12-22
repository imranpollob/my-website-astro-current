#[derive(Debug)]
struct Wallet {
    owner: String,
    balance: u64,
}

impl Wallet {
    fn new(owner: &str) -> Self {
        let owner = owner.to_string();
        Self { owner, balance: 0 }
    }

    fn deposit(&mut self, amount: u64) {
        self.balance += amount;
    }

    fn can_pay(&self, cost: u64) -> bool {
        self.balance >= cost
    }

    fn close(self) -> u64 {
        self.balance
    }
}

fn main() {
    // [card]
    let mut w = Wallet::new("Ana");
    w.deposit(30);
    println!("{}", w.can_pay(20));
    println!("{w:?}");
    assert_eq!(w.owner, "Ana"); // not shown
    let cash = w.close();
    println!("{cash}");
    // [end]
}
