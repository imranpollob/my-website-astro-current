fn main() {
    // show
    let mut tries = 0;
    let result = loop {
        tries += 1;
        if tries == 3 {
            break tries * 10;
        }
    };
    // end
    println!("{result}");
}
