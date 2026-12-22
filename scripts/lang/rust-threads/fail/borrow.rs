use std::thread;

fn main() {
    // [card]
    let list = vec![1, 2, 3];
    let job = thread::spawn(|| {
        println!("{list:?}");
    });
    job.join().unwrap();
    // [end]
}
