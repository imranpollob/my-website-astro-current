struct Wallet {
    owner: String,
    balance: u64,
}

// [card]
fn open(owner: String) -> Wallet {
    Wallet {
        owner,
        balance: 0,
    }
}
// [end]

fn main() {
    let w = open(String::from("Ana"));
    println!("{} {}", w.owner, w.balance);
}
