// one shared counter inside a scope: a Mutex is enough, no Arc
use std::sync::Mutex;
use std::thread;

fn main() {
    let hits = Mutex::new(0);
    thread::scope(|s| {
        s.spawn(|| *hits.lock().unwrap() += 1);
        s.spawn(|| *hits.lock().unwrap() += 1);
    });
    println!("{}", hits.lock().unwrap());
}
