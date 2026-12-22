fn main() {
    // [card]
    let mut v = vec![10, 20];
    v.push(30);
    for x in &mut v {
        *x += 1;
    }
    for x in &v {
        println!("{x}");
    }
    // [end]
}
