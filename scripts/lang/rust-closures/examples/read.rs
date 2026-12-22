fn main() {
    // [card]
    let names = vec!["Ana", "Bo"];
    let show = || println!("{names:?}");
    println!("{}", names.len());
    show();
    // [end]
}
