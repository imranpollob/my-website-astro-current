// [card]
fn spend(balance: u32) -> u32 {
    balance - 1
}
// [end]

fn main() {
    // [call]
    println!("{}", spend(0));
    // [end]
}
