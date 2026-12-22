fn main() {
    // [card]
    let n = Some(4);

    let big = matches!(n, Some(v) if v > 2);
    let low = matches!(n, Some(0 | 1));

    println!("{big} {low}");
    // [end]
}
