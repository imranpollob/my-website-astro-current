struct Version {
    major: u32,
    minor: u32,
}

fn main() {
    let mut v = [Version { major: 1, minor: 0 }];
    v.sort();
}
