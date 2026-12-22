use std::collections::HashSet;

fn main() {
    // [card]
    let mut seen = HashSet::new();
    println!("{}", seen.insert("Ana"));
    println!("{}", seen.insert("Bo"));
    println!("{}", seen.insert("Ana"));
    println!("{}", seen.len());
    // [end]
}
