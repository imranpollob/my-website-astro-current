fn sign(n: i32) -> &'static str {
    match n {
        n if n < 0 => "below zero",
        // [card]
        _ => "zero or more",
        // [end]
    }
}

fn main() {
    println!("{}", sign(-3));
    println!("{}", sign(8));
}
