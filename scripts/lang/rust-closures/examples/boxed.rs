// [card]
type Rule = Box<dyn Fn(u32) -> u32>;
// [end]

fn main() {
    // [call]
    let tip = 3;
    let rules: [Rule; 2] = [
        Box::new(|n| n * 2),
        Box::new(move |n| n + tip),
    ];
    for rule in &rules {
        println!("{}", rule(10));
    }
    // [end]
}
