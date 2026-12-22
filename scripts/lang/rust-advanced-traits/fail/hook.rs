#[allow(dead_code)]
// [card]
struct Coins(u64);
// [end]

fn main() {
    // [call]
    let a = Coins(2);
    let b = Coins(3);
    let total = a + b;
    // [end]
}
