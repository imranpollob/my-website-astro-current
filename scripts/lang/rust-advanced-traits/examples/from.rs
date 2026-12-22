#[derive(Debug)]
struct Coins(u64);

// [card]
impl From<u64> for Coins {
    fn from(n: u64) -> Coins {
        Coins(n)
    }
}
// [end]

fn main() {
    // [call]
    let a = Coins::from(5);
    let b: Coins = 7.into();
    // [end]
    println!("{} {}", a.0, b.0);
}
