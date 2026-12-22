// [def]
enum Event {
    Reorg { depth: u64 },
    Tick,
}
// [end]

// [card]
fn depth_of(e: Event) -> u64 {
    let Event::Reorg { depth } = e else {
        return 0;
    };
    depth
}
// [end]

fn main() {
    println!("{}", depth_of(Event::Reorg { depth: 3 }));
    println!("{}", depth_of(Event::Tick));
}
