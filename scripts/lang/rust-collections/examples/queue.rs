use std::collections::VecDeque;

fn main() {
    // [card]
    let mut line = VecDeque::new();
    line.push_back("Ana");
    line.push_back("Bo");
    line.push_back("Cy");
    println!("{:?}", line.pop_front());
    println!("{:?}", line.pop_front());
    println!("{}", line.len());
    // [end]
}
