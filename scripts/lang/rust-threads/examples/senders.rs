use std::sync::mpsc;
use std::thread;

fn main() {
    // [card]
    let (tx, rx) = mpsc::channel();
    for n in [10, 20, 30] {
        let tx = tx.clone();
        thread::spawn(move || tx.send(n));
    }
    drop(tx);
    let total: u32 = rx.iter().sum();
    println!("total {total}");
    // [end]
}
