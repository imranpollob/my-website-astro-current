// [def]
struct Tx {
    from: &'static str,
    fee: u64,
}
// [end]

// [card]
fn who(tx: Option<Tx>) -> &'static str {
    match tx {
        Some(Tx { fee: 0, .. }) => "free",
        Some(Tx { from, .. }) => from,
        None => "empty",
    }
}
// [end]

fn main() {
    let a = Tx { from: "ana", fee: 0 };
    let b = Tx { from: "bob", fee: 5 };
    println!("{}", who(Some(a)));
    println!("{}", who(Some(b)));
    println!("{}", who(None));
}
