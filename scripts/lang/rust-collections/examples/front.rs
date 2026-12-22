fn main() {
    // [card]
    let mut line = vec!["Ana", "Bo"];
    line.push("Cy");
    let first = line.remove(0);
    println!("{first} {line:?}");
    // [end]
}
