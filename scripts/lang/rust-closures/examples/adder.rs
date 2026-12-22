// [card]
fn plus(n: u8) -> impl Fn(u8) -> u8 {
    move |x| x + n
}
// [end]

fn main() {
    // [call]
    let add5 = plus(5);
    println!("{}", add5(1));
    // [end]
}
