use std::fmt;

// [card]
#[derive(Debug)]
struct Coins(u64);

impl fmt::Display for Coins {
    fn fmt(&self, f: &mut fmt::Formatter)
        -> fmt::Result {
        write!(f, "{} coins", self.0)
    }
}
// [end]

fn main() {
    let c = Coins(5);
    // [call]
    println!("{c}");
    println!("{c:?}");
    // [end]
}
