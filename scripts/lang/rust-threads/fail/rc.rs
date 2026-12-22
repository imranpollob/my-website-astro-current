use std::rc::Rc;
use std::thread;

fn main() {
    // [card]
    let name = Rc::new(String::from("Ana"));
    let copy = Rc::clone(&name);
    thread::spawn(move || {
        println!("{copy}");
    });
    // [end]
    println!("{name}");
}
