fn main() {
    // [card]
    let left = String::from("Hello, ");
    let right = String::from("world");
    let both = left + &right;
    println!("{both}");
    println!("{right}");
    // [end]
}
