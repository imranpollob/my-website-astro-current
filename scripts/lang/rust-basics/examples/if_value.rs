fn main() {
    // show
    let gas = 150;
    let speed = if gas > 100 {
        "fast"
    } else {
        "slow"
    };
    // end
    println!("{speed}");
}
