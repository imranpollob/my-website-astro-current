fn main() {
    // [card]
    let mut base = String::from("ru");
    base.push_str("st");
    let pet = format!("{base}y");
    let all = base + " " + &pet;
    println!("{all}");
    println!("{pet}");
    // [end]
}
