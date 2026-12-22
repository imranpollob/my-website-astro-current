fn main() {
    let tip = 3;
    let rules = [
        |n: u32| n * 2,
        move |n: u32| n + tip,
    ];
    println!("{}", rules[0](10));
}
