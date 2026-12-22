// [card]
fn reorg(depth: u32) -> String {
    match depth {
        0 => "none".into(),
        d @ 1..=6 => format!("short: {d}"),
        d => format!("deep: {d}"),
    }
}
// [end]

fn main() {
    println!("{}", reorg(2));
    println!("{}", reorg(9));
}
