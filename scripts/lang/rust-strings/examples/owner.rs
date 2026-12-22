fn main() {
    // [card]
    let mut s = String::from("hello");
    println!("length {}, capacity {}", s.len(), s.capacity()); // not shown
    s.push_str(" world");
    println!("{s}");
    // [end]
    println!("length {}, capacity {}", s.len(), s.capacity());
}
