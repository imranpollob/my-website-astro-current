#![allow(dead_code)] // the fields are only read by Debug

// [card]
#[derive(Debug)]
struct Point {
    x: i32,
    y: i32,
}
// [end]

fn main() {
    let p = Point { x: 1, y: 2 };
    println!("{p:?}");
}
