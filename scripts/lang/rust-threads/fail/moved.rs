use std::thread;

fn main() {
    // [card]
    let list = vec![1, 2, 3];
    let job = thread::spawn(move || {
        println!("{list:?}");
    });
    println!("{}", list.len());
    // [end]
    job.join().unwrap();
}
