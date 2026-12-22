use std::slice::from_raw_parts_mut;

fn split(list: &mut [i32], mid: usize) -> (&mut [i32], &mut [i32]) {
    let len = list.len();
    let p = list.as_mut_ptr();
    assert!(mid <= len);
    // SAFETY: in bounds, and no overlap.
    unsafe { (from_raw_parts_mut(p, mid), from_raw_parts_mut(p.add(mid), len - mid)) }
}

fn main() {
    let mut list = [1, 2, 3, 4];
    let (left, _right) = split(&mut list, 9);
    left[0] = 10;
}
