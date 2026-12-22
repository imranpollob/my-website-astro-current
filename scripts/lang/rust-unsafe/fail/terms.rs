unsafe fn first(list: &[i32]) -> i32 {
    unsafe { *list.get_unchecked(0) }
}

fn main() {
    let list = [7, 8];
    let x = first(&list);
    println!("{x}");
}
