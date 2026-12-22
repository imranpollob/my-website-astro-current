fn main() {
    // [card]
    let mut list = vec![1, 2, 3];
    unsafe {
        let first = &list[0];
        list.push(4);
        println!("{first}");
    }
    // [end]
}
