// [card]
union Bits {
    float: f32,
    whole: u32,
}
// [end]

fn main() {
    // [use]
    let b = Bits { float: 1.0 };
    // SAFETY: any 4 bytes make a u32.
    let n = unsafe { b.whole };
    // [end]
    // SAFETY: float was the field written.
    println!("{:?} {n}", unsafe { b.float });
    println!("{:02x?}", 1.0_f32.to_ne_bytes());
}
