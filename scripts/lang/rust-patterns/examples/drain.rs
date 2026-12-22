fn main() {
    // [card]
    let mut jobs = vec![1, 2, 3];
    while let Some(job) = jobs.pop() {
        println!("run {job}");
    }
    println!("left: {}", jobs.len());
    // [end]
}
