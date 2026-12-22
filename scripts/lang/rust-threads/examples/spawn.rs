use std::thread;

fn main() {
    // [card]
    thread::spawn(|| {
        println!("hello from the helper");
    });
    println!("hello from main");
    // [end]
}
