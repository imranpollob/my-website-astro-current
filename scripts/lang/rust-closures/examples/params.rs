// [card]
fn twice(mut job: impl FnMut()) {
    job();
    job();
}
// [end]

fn main() {
    // [call]
    let mut n = 0;
    twice(|| n += 1);
    println!("{n}");
    // [end]
}
