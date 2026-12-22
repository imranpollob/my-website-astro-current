use std::thread;

fn main() {
    let mut hits = 0;
    // [card]
    thread::scope(|s| {
        s.spawn(|| hits += 1);
        s.spawn(|| hits += 1);
    });
    // [end]
    println!("{hits}");
}
