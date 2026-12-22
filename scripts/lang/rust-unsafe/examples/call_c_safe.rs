unsafe extern "C" {
    // [card]
    safe fn abs(input: i32) -> i32;
    // [end]
}

fn main() {
    println!("{}", abs(-3));
}
