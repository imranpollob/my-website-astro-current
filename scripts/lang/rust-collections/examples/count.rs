use std::collections::HashMap;

fn main() {
    // [card]
    let words = ["tea", "jam", "tea"];
    let mut seen = HashMap::new();
    for word in words {
        let n = seen.entry(word).or_insert(0);
        *n += 1;
    }
    println!("{:?}", seen.get("tea"));
    println!("{:?}", seen.get("jam"));
    // [end]
}
