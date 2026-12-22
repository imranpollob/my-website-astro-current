fn main() {
    // [card]
    let mut count = 0;
    let mut tick = || count += 1;
    tick();
    tick();
    println!("{count}");
    // [end]
}
