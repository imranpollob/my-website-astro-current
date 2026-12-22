// The type the syntax card names: an integer closure with no types written.
fn main() {
    let double = |n| n * 2;
    println!("{}", std::any::type_name_of_val(&double(5)));
}
