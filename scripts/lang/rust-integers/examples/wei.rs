fn main() {
    let wei_per_ether: u64 = 10u64.pow(18);
    println!("{}", u64::MAX / wei_per_ether);
}
