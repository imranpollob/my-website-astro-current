fn main() {
    // [card]
    let name = String::from("Ana");
    let hand_over = || name;
    let got = hand_over();
    println!("{got}");
    // [end]
}
