fn main() {
    // [card]
    let mut s = String::from("lo");
    s.push('g');
    s.push_str(" in");
    let user = "Ana";
    let msg = format!("{s}: {user}");
    println!("{msg}");
    println!("{s} {user}");
    // [end]
}
