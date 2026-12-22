struct Wallet {
    balance: u64,
}

fn main() {
    let w = Wallet { balance: 50 };
    println!("{w:?}");
    println!("{}", w.balance);
}
