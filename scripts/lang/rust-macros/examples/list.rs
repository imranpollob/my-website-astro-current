// [card]
macro_rules! list {
    ($($x:expr),*) => {{
        let mut v = Vec::new();
        $(v.push($x);)*
        v
    }};
}
// [end]

fn main() {
    // [call]
    let v = list![10, 20, 30];
    println!("{v:?}");
    // [end]
}
