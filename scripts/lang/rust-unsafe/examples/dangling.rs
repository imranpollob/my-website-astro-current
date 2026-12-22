fn main() {
    // [card]
    let mut list = vec![1, 2, 3];
    let first = &raw const list[0];
    list.push(4);
    println!("{}", unsafe { *first });
    // [end]
}
