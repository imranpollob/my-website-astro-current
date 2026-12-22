// [card]
macro_rules! double {
    ($x:expr) => {
        $x * 2
    };
}
// [end]

fn main() {
    println!("{}", double!(3 + 4));
}
