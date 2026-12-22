use std::thread;

fn main() {
    let mut hits = 0;
    let mut misses = 0;
    // [card]
    thread::scope(|s| {
        s.spawn(|| hits += 1);
        s.spawn(|| misses += 1);
    });
    // [end]
    println!("{hits} {misses}");
}
