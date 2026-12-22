macro_rules! list {
    ($($x:expr),*) => {{
        let mut v = Vec::new();
        $(v.push($x);)*
        v
    }};
}

fn main() {
    // [card]
    let v: Vec<i32> = list![0; 3];
    // [end]
    println!("{v:?}");
}
