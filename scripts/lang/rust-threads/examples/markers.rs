// the types the card marks as safe: this only compiles if each bound holds
use std::cell::Cell;
use std::sync::Arc;

fn sendable<T: Send>() {}
fn shareable<T: Sync>() {}

fn main() {
    sendable::<i32>();
    shareable::<i32>();
    sendable::<Cell<i32>>();
    sendable::<Arc<i32>>();
    shareable::<Arc<i32>>();
}
