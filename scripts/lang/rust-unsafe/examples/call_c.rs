// [card]
unsafe extern "C" {
    fn abs(input: i32) -> i32;
}
// [end]

fn main() {
    // [use]
    // SAFETY: -3 has a positive i32.
    let x = unsafe { abs(-3) };
    println!("{x}");
    // [end]
}
