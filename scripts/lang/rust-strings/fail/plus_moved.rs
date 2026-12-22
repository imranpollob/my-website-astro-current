fn main() {
    // [card]
    let left = String::from("Hello, ");
    let right = String::from("world");
    let both = left + &right;
    println!("{left}");
    // [end]
    println!("{both} {right}");
}
