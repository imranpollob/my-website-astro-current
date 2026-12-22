// [card]
fn share(pot: u64, users: u64) -> u64 {
    pot / users
}
// [end]

fn main() {
    println!("{:?}", 100u64.checked_div(0));
    println!("{}", share(100, 0));
}
