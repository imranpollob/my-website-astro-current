fn main() {
    // [card]
    let kept;
    {
        let lit = "hello";
        kept = lit;
    }
    println!("{kept}");
    // [end]
}
