// [card]
struct Meters(u64);
struct Seconds(u64);
struct Reset;
// [end]

fn run(d: Meters, t: Seconds) {
    println!("{} m in {} s", d.0, t.0);
}

fn main() {
    // [call]
    let d = Meters(100);
    let t = Seconds(12);
    let signal = Reset;
    run(d, t);
    // [end]
    let _ = signal;
}
