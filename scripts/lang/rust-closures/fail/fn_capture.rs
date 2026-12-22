fn main() {
    let tax = 5;
    // [card]
    fn total(price: u32) -> u32 {
        price + tax
    }
    // [end]
    total(20);
}
