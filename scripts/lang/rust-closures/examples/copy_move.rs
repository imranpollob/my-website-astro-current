fn main() {
    // [card]
    let mut count = 0;
    let mut tick = move || {
        count += 1;
        count
    };
    tick();
    println!("{}", tick());
    println!("{count}");
    // [end]
}
