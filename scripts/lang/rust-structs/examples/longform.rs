struct Wallet {
    owner: String,
    balance: u64,
}

#[allow(clippy::redundant_field_names)]
fn open(owner: String) -> Wallet {
    Wallet {
        owner: owner,
        balance: 0,
    }
}

fn main() {
    let w = open(String::from("Ana"));
    println!("{} {}", w.owner, w.balance);
}
