use std::thread;

fn main() {
    // [card]
    let name = String::from("Ana");
    let job = thread::spawn(move || {
        format!("hi {name}")
    });
    println!("waiting");
    let text = job.join().unwrap();
    println!("{text}");
    // [end]
}
