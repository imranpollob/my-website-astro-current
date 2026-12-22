fn main() {
    // [card]
    let x = Some(5);
    let y = 10;
    match x {
        Some(50) => println!("fifty"),
        Some(y) => println!("got {y}"),
        _ => println!("other"),
    }
    println!("y is {y}");
    // [end]
}
