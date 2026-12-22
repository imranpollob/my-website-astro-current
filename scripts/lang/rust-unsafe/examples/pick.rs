// [card]
fn pick(list: &[i32], i: usize) -> i32 {
    if i < list.len() {
        // SAFETY: i was checked above.
        unsafe { *list.get_unchecked(i) }
    } else {
        0
    }
}
// [end]

fn main() {
    println!("{} {}", pick(&[1, 2, 3], 2), pick(&[1, 2, 3], 3));
}
