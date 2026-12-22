use std::collections::HashMap;

// [card]
#[derive(PartialEq, Eq, Hash)]
struct Coins(u64);
// [end]

fn main() {
    // [call]
    let mut prices = HashMap::new();
    prices.insert(Coins(5), "tea");
    let found = prices.get(&Coins(5));
    println!("{found:?}");
    // [end]
}
