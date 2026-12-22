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

fn main() {
    // [card]
    let a = wallet("Ana", 50);
    let b = Wallet {
        owner: String::from("Bo"),
        ..a
    };
    println!("{} {}", b.owner, b.balance);
    println!("{}", a.owner);
    // [end]
}
