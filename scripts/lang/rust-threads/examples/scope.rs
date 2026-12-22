use std::thread;

fn main() {
    // [card]
    let n = vec![1, 2, 3, 4];
    let total = thread::scope(|s| {
        let a = s.spawn(|| n[0] + n[1]);
        let b = s.spawn(|| n[2] + n[3]);
        a.join().unwrap()
            + b.join().unwrap()
    });
    println!("{total} from {n:?}");
    // [end]
}
