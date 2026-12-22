// [card]
fn place(p: (i32, i32)) -> String {
    match p {
        (0, 0) => "origin".into(),
        (x, 0) => format!("on x at {x}"),
        (0, y) => format!("on y at {y}"),
        (x, y) => format!("at {x}, {y}"),
    }
}
// [end]

fn main() {
    println!("{}", place((0, 7)));
    println!("{}", place((3, 4)));
}
