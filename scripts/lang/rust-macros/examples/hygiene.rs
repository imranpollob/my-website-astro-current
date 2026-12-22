// [card]
macro_rules! own_x {
    () => {
        let x = 99;
        println!("inside {x}");
    };
}
// [end]

fn main() {
    // [call]
    let x = 1;
    own_x!();
    println!("outside {x}");
    // [end]
}
