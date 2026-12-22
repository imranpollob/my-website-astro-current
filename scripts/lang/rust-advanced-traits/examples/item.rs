struct Countdown(u32);

// [card]
impl Iterator for Countdown {
    type Item = u32;
    // [end]
    fn next(&mut self) -> Option<u32> {
        if self.0 == 0 {
            return None;
        }
        self.0 -= 1;
        Some(self.0 + 1)
    }
}

fn main() {
    let mut c = Countdown(2);
    println!("{:?}", c.next());
    println!("{:?}", c.next());
    println!("{:?}", c.next());
}
