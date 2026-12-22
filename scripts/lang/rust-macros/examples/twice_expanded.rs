fn main() {
    let mut n = 0;
    let mut next = || {
        n += 1;
        n
    };
    // [call]
    let sum = next() + next();
    // [end]
    println!("{sum}");
}
