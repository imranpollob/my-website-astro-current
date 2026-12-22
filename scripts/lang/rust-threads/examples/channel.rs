use std::sync::mpsc;
use std::thread;

fn main() {
    // [card]
    let (tx, rx) = mpsc::channel();
    thread::spawn(move || {
        let note = String::from("done");
        tx.send(note).unwrap();
    });
    let got = rx.recv().unwrap();
    println!("got {got}");
    // [end]
}
