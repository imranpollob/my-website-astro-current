// [card]
fn check(x: Option<u32>, y: u32)
    -> &'static str {
    match x {
        Some(n) if n == y => "same",
        Some(_) => "different",
        None => "empty",
    }
}
// [end]

fn main() {
    println!("{}", check(Some(5), 10));
    println!("{}", check(Some(10), 10));
    println!("{}", check(None, 10));
}
