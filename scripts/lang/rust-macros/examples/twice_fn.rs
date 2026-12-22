// [card]
fn twice(x: i32) -> i32 {
    x + x
}
// [end]

fn main() {
    let mut n = 0;
    let mut next = || {
        n += 1;
        n
    };
    // [call]
    let sum = twice(next());
    // [end]
    println!("{sum}");
}
