#![allow(clippy::vec_init_then_push)]

fn main() {
    let v = {
        // [card]
        let mut v = Vec::new();
        v.push(10);
        v.push(20);
        v.push(30);
        v
        // [end]
    };
    println!("{v:?}");
}
