use std::collections::BTreeMap;

fn main() {
    // [card]
    let mut top = BTreeMap::new();
    top.insert(30, "Cy");
    top.insert(10, "Ana");
    top.insert(20, "Bo");
    for (score, name) in &top {
        println!("{score} {name}");
    }
    // [end]
}
