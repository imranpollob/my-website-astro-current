fn main() {
    // [card]
    let row = (7, "ana", 40, true);

    let (id, _, fee, _) = row;
    println!("{id} {fee}");

    let (first, .., last) = row;
    println!("{first} {last}");
    // [end]
}
