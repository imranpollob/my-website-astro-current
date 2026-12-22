// [card]
fn total(nums: &[i32]) -> i32 {
    nums.iter().sum()
}
// [end]

fn main() {
    // [call]
    let arr = [1, 2, 3, 4];
    let mut list = vec![10, 20];
    list.push(30);
    println!("{}", total(&arr));
    println!("{}", total(&list));
    println!("{}", total(&list[1..]));
    // [end]
}
