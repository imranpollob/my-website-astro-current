// [card]
#[derive(Debug)]
struct Wallet {
    owner: String,
    balance: u64,
}
// [end]

fn main() {
    let w = Wallet {
        owner: String::from("Ana"),
        balance: 50,
    };
    // [call]
    println!("{w:?}");
    // [end]
    println!("{} {}", w.owner, w.balance);
}
