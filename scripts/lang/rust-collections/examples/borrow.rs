fn main() {
    let v = vec![String::from("Ana")];
    // [fix]
    for name in &v {
        println!("{name}");
    }
    // [end]
    println!("{}", v.len());
}
