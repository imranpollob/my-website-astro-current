use std::rc::Rc;
use std::thread;

struct Job {
    name: Rc<String>,
}

fn main() {
    let job = Job {
        name: Rc::new(String::from("Ana")),
    };
    thread::spawn(move || {
        let job = job;
        println!("{}", job.name);
    });
}
