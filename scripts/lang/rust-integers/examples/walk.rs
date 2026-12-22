fn main() {
    // [card]
    let mut balance: u64 = 50;
    for amount in [30, 80] {
        match balance.checked_sub(amount) {
            Some(rest) => balance = rest,
            None => println!("not enough"),
        }
    }
    println!("{balance}");
    // [end]
}
