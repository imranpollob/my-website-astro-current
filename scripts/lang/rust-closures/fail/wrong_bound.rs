fn twice(job: impl Fn()) {
    job();
    job();
}

fn main() {
    let mut n = 0;
    twice(|| n += 1);
    println!("{n}");
}
