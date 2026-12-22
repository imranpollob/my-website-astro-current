fn main() {
    // [card]
    let seats = [7, 8];
    let spare = || {
        println!("working...");
        0
    };
    let a = seats.get(1).copied();
    println!("{}", a.unwrap_or_else(spare));
    let b = seats.get(9).copied();
    println!("{}", b.unwrap_or_else(spare));
    // [end]
}
