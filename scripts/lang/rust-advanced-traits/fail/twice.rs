struct Countdown(u32);

// [card]
impl Iterator for Countdown {
    type Item = u32;
    // [end]
    fn next(&mut self) -> Option<u32> {
        Some(self.0)
    }
}

// [second]
impl Iterator for Countdown {
    type Item = String;
    // [end]
    fn next(&mut self) -> Option<String> {
        None
    }
}

fn main() {}
