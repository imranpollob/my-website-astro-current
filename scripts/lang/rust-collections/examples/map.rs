use std::collections::HashMap;

fn main() {
    // [card]
    let mut ages = HashMap::new();
    ages.insert("Ana", 30);
    ages.insert("Bo", 25);
    ages.insert("Bo", 26);
    println!("{:?}", ages.get("Bo"));
    println!("{:?}", ages.get("Cy"));
    // [end]
}
