fn main() {
    // [card]
    let x: u8 = 200;
    let a = x.saturating_add(100);
    let b = x.wrapping_add(100);
    let c = x.overflowing_add(100);
    println!("{a} {b} {c:?}");
    // [end]
    println!("{}", 3u8.saturating_sub(5));
}
