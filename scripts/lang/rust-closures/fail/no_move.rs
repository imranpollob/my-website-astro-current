fn plus(n: u8) -> impl Fn(u8) -> u8 {
    // [card]
    |x| x + n
    // [end]
}

fn main() {
    let add5 = plus(5);
    println!("{}", add5(1));
}
