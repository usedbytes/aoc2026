use std::env;
use std::fs::File;
use std::io::{self, BufRead};

fn main() -> io::Result<()> {
    let args: Vec<String> = env::args().collect();
    let fname = &args[1];

    let file = File::open(fname)?;
    let reader = io::BufReader::new(file);

    for line in reader.lines() {
        let l = String::from(line?);

        println!("{:}", l);
    }

    Ok(())
}
