use std::fmt;
use std::ops::Add;

#[derive(Debug, Clone, Copy, Default)]
#[derive(PartialEq, Eq, PartialOrd, Ord)]
struct Coins(u64);

impl Add for Coins {
    type Output = Coins;
    fn add(self, rhs: Coins) -> Coins {
        Coins(self.0 + rhs.0)
    }
}

impl From<u64> for Coins {
    fn from(n: u64) -> Coins {
        Coins(n)
    }
}

impl fmt::Display for Coins {
    fn fmt(&self, f: &mut fmt::Formatter)
        -> fmt::Result {
        write!(f, "{} coins", self.0)
    }
}

fn main() {
    // [card]
    let a = Coins::from(7);
    let b: Coins = 2.into();
    let mut row = [a, b, Coins::default()];
    row.sort();
    let total = row[0] + row[1] + row[2];
    println!("{total}");
    println!("{total:?}");
    println!("{}", total == Coins(9));
    // [end]
}
