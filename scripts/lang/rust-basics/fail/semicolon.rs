// show
fn cost(gas: u64, price: u64) -> u64 {
    gas * price;
}
// end

fn main() {
    println!("{}", cost(21_000, 3));
}
