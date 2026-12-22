use std::slice::from_raw_parts_mut;

// [card]
fn split(list: &mut [i32], mid: usize)
    -> (&mut [i32], &mut [i32]) {
    let len = list.len();
    let p = list.as_mut_ptr();
    assert!(mid <= len);
    // SAFETY: in bounds, and no overlap.
    unsafe {
        let q = p.add(mid);
        (from_raw_parts_mut(p, mid),
        from_raw_parts_mut(q, len - mid))
    }
    // [end]
}

fn main() {
    // [use]
    let mut list = [1, 2, 3, 4];
    let (left, right) = split(&mut list, 2);
    left[0] = 10;
    right[0] = 30;
    // [end]
    println!("{list:?}");
}
