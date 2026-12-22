// [card]
use std::ops::Add;

struct Coins(u64);

impl Add for Coins {
    type Output = Coins;
    fn add(self, rhs: Coins) -> Coins {
        Coins(self.0 + rhs.0)
    }
}
// [end]

fn main() {
    let a = Coins(2);
    let b = Coins(3);
    let total = a + b;
    println!("{}", total.0);
}
