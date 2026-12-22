use std::thread;

struct Slot(*mut i32);

impl Drop for Slot {
    fn drop(&mut self) {
        // SAFETY: the pointer came from Box::into_raw, and only this Slot frees it.
        drop(unsafe { Box::from_raw(self.0) });
    }
}

fn main() {
    let slot = Slot(Box::into_raw(Box::new(7)));
    thread::spawn(move || {
        let slot = slot;
        // SAFETY: this Slot is the only owner of the number.
        println!("{}", unsafe { *slot.0 });
    })
    .join()
    .unwrap();
}
