fn main() {
    // [card]
    let mut acct = ("ana", 10);
    let (_, bal) = &mut acct;
    *bal += 5;
    println!("{}", acct.1);

    let point = &(3, 4);
    let &(x, y) = point;
    println!("{}", x + y);
    // [end]
}
