use std::ops::Add;

// [card]
#[derive(Clone, Copy)]
struct Coins(u64);
// [end]

impl Add for Coins {
    type Output = Coins;
    fn add(self, rhs: Coins) -> Coins {
        Coins(self.0 + rhs.0)
    }
}

fn main() {
    let a = Coins(2);
    let b = Coins(3);
    let total = a + b;
    println!("{}", a.0);
    println!("{}", total.0);
}
