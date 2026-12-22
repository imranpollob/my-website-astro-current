static mut HITS: u32 = 0;

fn main() {
    let r = unsafe { &HITS };
    println!("{r}");
}
