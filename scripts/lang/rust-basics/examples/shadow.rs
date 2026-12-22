fn main() {
    // show
    let fee = 5;
    let fee = fee + 1;
    {
        let fee = fee * 2;
        println!("in {fee}");
    }
    println!("out {fee}");
    // end
}
