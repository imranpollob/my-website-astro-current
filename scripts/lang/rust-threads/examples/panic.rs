use std::thread;

fn main() {
    // [card]
    let job = thread::spawn(|| -> u32 {
        panic!("out of ink");
    });
    match job.join() {
        Ok(n) => println!("{n} pages"),
        Err(_) => println!("it panicked"),
    }
    println!("main still runs");
    // [end]
}
