use std::sync::mpsc;

fn main() {
    let (tx, rx) = mpsc::channel();
    let note = String::from("done");
    tx.send(note).unwrap();
    println!("{note}");
    println!("{}", rx.recv().unwrap());
}
