fn main() {
    // [card]
    let total: u8 = 200;
    let small = total.checked_add(55);
    let big = total.checked_add(100);
    println!("{small:?}");
    println!("{big:?}");
    // [end]
}
