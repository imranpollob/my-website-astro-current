use std::thread;

fn main() {
    let list = vec![1, 2, 3];
    let job = thread::spawn(move || {
        println!("{list:?}");
    });
    job.join().unwrap();
}
