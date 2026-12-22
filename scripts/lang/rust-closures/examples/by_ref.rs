// The counter of copy_move.rs without `move`: it changes the original.
fn main() {
    let mut count = 0;
    let mut tick = || {
        count += 1;
        count
    };
    tick();
    println!("{}", tick());
    println!("{count}");
}
