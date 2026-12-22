use std::ops::Add;

struct Coins(u64);

impl Add for Coins {
    type Output = Coins;
    fn add(self, rhs: Coins) -> Coins {
        Coins(self.0 + rhs.0)
    }
}

fn main() {
    // [card]
    let a = Coins(2);
    let b = Coins(3);
    let total = a + b;
    println!("{}", a.0);
    // [end]
    println!("{}", total.0);
}
