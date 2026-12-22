// [card]
fn status(confs: u32) -> &'static str {
    match confs {
        0 => "pending",
        1 | 2 => "seen",
        3..=11 => "likely",
        12.. => "settled",
    }
}
// [end]

fn main() {
    for n in [0, 2, 7, 40] {
        println!("{}", status(n));
    }
}
