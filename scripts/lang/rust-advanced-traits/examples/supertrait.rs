use std::fmt;

struct Coins(u64);

impl fmt::Display for Coins {
    fn fmt(&self, f: &mut fmt::Formatter)
        -> fmt::Result {
        write!(f, "{} coins", self.0)
    }
}

// [card]
trait Receipt: fmt::Display {
    fn receipt(&self) -> String {
        format!("Paid {self}")
    }
}

impl Receipt for Coins {}
// [end]

fn main() {
    println!("{}", Coins(5).receipt());
}
