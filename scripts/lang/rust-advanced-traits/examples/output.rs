use std::time::{Duration, Instant};

fn main() {
    let start = Instant::now();
    // [card]
    let pause = Duration::from_secs(3);
    let end = start + pause; // Instant
    let wait = end - start; // Duration
    // [end]
    println!("{}", wait.as_secs());
}
