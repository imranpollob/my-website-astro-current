fn main() {
    let top: u8 = 255;
    println!("{}", top.wrapping_add(1));
    println!("{}", 200u8.wrapping_add(100));
}
