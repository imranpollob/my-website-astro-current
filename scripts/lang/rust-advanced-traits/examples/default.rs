#[derive(Debug, Default)]
struct Coins(u64);

// [card]
#[derive(Debug, Default)]
struct Wallet {
    owner: String,
    coins: Coins,
    tags: Vec<String>,
}
// [end]

fn main() {
    // [call]
    let w = Wallet {
        owner: "Ana".to_string(),
        ..Default::default()
    };
    // [end]
    println!("{} {} {}", w.owner, w.coins.0, w.tags.len());
}
