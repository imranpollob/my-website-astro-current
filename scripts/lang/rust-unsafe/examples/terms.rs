// [card]
/// # Safety
/// `list` must not be empty.
unsafe fn first(list: &[i32]) -> i32 {
    // SAFETY: list is not empty.
    unsafe { *list.get_unchecked(0) }
}
// [end]

fn main() {
    let list = [7, 8];
    // [call]
    // SAFETY: this list has two items.
    let x = unsafe { first(&list) };
    // [end]
    println!("{x}");
}
