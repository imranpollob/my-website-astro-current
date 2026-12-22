use std::sync::mpsc;
use std::thread;
use std::time::Duration;

fn main() {
    let (tx, rx) = mpsc::channel::<u32>();
    for n in [10, 20, 30] {
        let tx = tx.clone();
        thread::spawn(move || tx.send(n));
    }
    let mut total = 0;
    let wait = Duration::from_millis(500);
    while let Ok(n) = rx.recv_timeout(wait) {
        total += n;
    }
    println!("total {total}");
    println!("{:?}", rx.recv_timeout(wait));
    drop(tx);
    println!("{:?}", rx.recv_timeout(wait));
}
