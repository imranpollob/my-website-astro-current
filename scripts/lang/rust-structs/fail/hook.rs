struct Wallet {
    balance: u64,
}

// [card]
impl Wallet {
    fn close(self) -> u64 {
        self.balance
    }
}
// [end]

fn main() {
    // [call]
    let w = Wallet { balance: 50 };
    let cash = w.close();
    println!("{cash} {}", w.balance);
    // [end]
}
