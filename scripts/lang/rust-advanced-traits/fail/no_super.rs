use std::fmt;

trait Receipt: fmt::Display {}

struct Ticket;

impl Receipt for Ticket {}

fn main() {}
