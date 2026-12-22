struct Coins(u64);

fn main() {
    let c = Coins(5);
    println!("{}", c);
    println!("{}", c.0);
}
