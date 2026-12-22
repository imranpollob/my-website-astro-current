use std::fmt::{Debug, Formatter, Result};

struct Point {
    x: i32,
    y: i32,
}

impl Debug for Point {
    fn fmt(&self, f: &mut Formatter) -> Result {
        // [card]
        f.debug_struct("Point")
            .field("x", &self.x)
            .field("y", &self.y)
            .finish()
        // [end]
    }
}

fn main() {
    let p = Point { x: 1, y: 2 };
    println!("{p:?}");
}
