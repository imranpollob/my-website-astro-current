// [card]
fn shout(name: &str) {
    println!("{name}!");
}
// [end]

fn main() {
    // [call]
    let owned = String::from("Bea");
    shout(&owned);
    shout("Ana");
    shout(&owned[0..2]);
    // [end]
}
