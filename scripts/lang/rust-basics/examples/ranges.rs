fn main() {
    // show
    let mut n = 3;
    while n > 0 {
        println!("{n}");
        n -= 1;
    }
    for i in 1..4 {
        println!("{i}");
    }
    // end
    for i in 1..=4 {
        println!("{i}");
    }
}
