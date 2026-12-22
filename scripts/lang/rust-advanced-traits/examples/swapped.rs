// [card]
#[derive(PartialEq, Eq, PartialOrd, Ord)]
struct Version {
    minor: u32,
    major: u32,
}
// [end]

fn v(major: u32, minor: u32) -> Version {
    Version { major, minor }
}

fn main() {
    let mut all = [v(2, 0), v(1, 10), v(1, 9)];
    all.sort();
    for x in &all {
        println!("{}.{}", x.major, x.minor);
    }
}
