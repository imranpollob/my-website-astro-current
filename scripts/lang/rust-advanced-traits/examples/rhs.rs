use std::ops::Add;

#[derive(Clone, Copy)]
struct Coins(u64);

impl Add for Coins {
    type Output = Coins;
    fn add(self, rhs: Coins) -> Coins {
        Coins(self.0 + rhs.0)
    }
}

// [card]
impl Add<u64> for Coins {
    type Output = Coins;
    fn add(self, rhs: u64) -> Coins {
        Coins(self.0 + rhs)
    }
}
// [end]

fn main() {
    let a = Coins(2);
    // [call]
    let x = a + Coins(3);
    let y = a + 10;
    // [end]
    println!("{} {}", x.0, y.0);
}
