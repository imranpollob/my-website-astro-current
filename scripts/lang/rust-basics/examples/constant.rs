// show
const MAX_GAS: u64 = 30_000_000;

fn fits(gas: u64) -> bool {
    gas <= MAX_GAS
}
// end

fn main() {
    println!("{}", fits(21_000));
}
