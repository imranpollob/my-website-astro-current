// [card]
static mut HITS: u32 = 0;

fn main() {
    // SAFETY: only one thread runs here.
    unsafe {
        HITS += 1;
    }
    // [end]
    // SAFETY: only one thread runs here.
    let n = unsafe { HITS };
    println!("{n}");
}
