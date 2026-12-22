fn main() {
    let mut list = [1, 2, 3, 4];
    let (left, right) = list.split_at_mut(2);
    left[0] = 10;
    right[0] = 30;
    println!("{list:?}");
}
