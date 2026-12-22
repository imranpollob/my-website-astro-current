use std::any::type_name_of_val as ty;
use std::mem::size_of_val as size;

fn main() {
    // show
    let count = 3;
    let price = 0.5;
    let live = true;
    let grade = 'A';
    let block: u64 = 7;
    let len = "abc".len();
    // end
    println!("{count} {} {}", ty(&count), size(&count));
    println!("{price} {} {}", ty(&price), size(&price));
    println!("{live} {} {}", ty(&live), size(&live));
    println!("{grade} {} {}", ty(&grade), size(&grade));
    println!("{block} {} {}", ty(&block), size(&block));
    println!("{len} {} {}", ty(&len), size(&len));
}
