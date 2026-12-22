// [card]
struct Wallet {
    owner: String,
    balance: u64,
}
// [end]

fn main() {
    // [call]
    let w = Wallet {
        owner: String::from("Ana"),
        balance: 50,
    };
    println!("{} {}", w.owner, w.balance);
    // [end]
}
