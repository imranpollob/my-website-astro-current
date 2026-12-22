fn main() {
    // [card]
    let mut list = vec![1, 2];
    let mut add = || list.push(3);
    println!("{list:?}");
    add();
    // [end]
}
