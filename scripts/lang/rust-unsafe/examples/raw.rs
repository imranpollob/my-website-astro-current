fn main() {
    // [card]
    let mut n = 5;
    let a = &raw mut n;
    let b = a;
    unsafe {
        *a = 6;
        println!("{}", *b);
    }
    // [end]
}
