use std::collections::HashMap;

fn main() {
    let name = String::from("Ana");
    let mut ages = HashMap::new();
    // [fix]
    ages.insert(name.clone(), 30);
    // [end]
    println!("{name}");
}
