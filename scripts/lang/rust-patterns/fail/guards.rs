// [card]
fn sign(n: i32) -> &'static str {
    match n {
        n if n < 0 => "below zero",
        n if n >= 0 => "zero or more",
    }
}
// [end]

fn main() {
    println!("{}", sign(1));
}
