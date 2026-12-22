struct Wallet {
    owner: String,
    balance: u64,
}

// [card]
impl Wallet {
    fn new(owner: &str) -> Self {
        Self {
            owner: owner.to_string(),
            balance: 0,
        }
    }
}
// [end]

fn main() {
    // [call]
    let w = Wallet::new("Ana");
    // [end]
    println!("{} {}", w.owner, w.balance);
}
