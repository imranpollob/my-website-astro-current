// [card]
#[derive(PartialEq, Eq)]
struct Coins(u64);
// [end]

fn main() {
    // [call]
    let same = Coins(5) == Coins(5);
    let x = f64::NAN;
    let y = x;
    println!("{same} {}", x == y);
    // [end]
}
