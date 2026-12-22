use std::thread;

fn main() {
    // [card]
    let job = thread::spawn(|| 6 * 7);
    println!("main keeps working");
    let answer = job.join().unwrap();
    println!("answer: {answer}");
    // [end]
}
