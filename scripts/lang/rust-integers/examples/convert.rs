fn main() {
    // [card]
    let a = u8::try_from(40_u32);
    let b = u8::try_from(300_u32);
    println!("{a:?}");
    println!("{b:?}");
    // [end]
    let c: Result<u8, _> = 300_u32.try_into();
    assert!(c.is_err());
}
