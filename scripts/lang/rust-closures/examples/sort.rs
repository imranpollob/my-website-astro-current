fn main() {
    // [card]
    let goal = 10;
    let mut bids = [3_u32, 12, 9, 20];
    bids.sort_by_key(|b| b.abs_diff(goal));
    println!("{bids:?}");
    // [end]
}
