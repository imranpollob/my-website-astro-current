fn main() {
    // [card]
    let mut list = [1, 2, 3, 4];
    let left = &mut list[..2];
    let right = &mut list[2..];
    left[0] = 10;
    right[0] = 30;
    // [end]
    println!("{list:?}");
}
