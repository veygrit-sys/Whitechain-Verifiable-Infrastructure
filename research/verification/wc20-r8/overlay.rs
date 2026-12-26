// Add-only sorted delta. Caller pins immutable, unique, sorted 20-byte key files.
use std::{
    fs::File,
    io::{self, BufWriter, Read, Write},
};
fn main() -> io::Result<()> {
    let a: Vec<_> = std::env::args().collect();
    let mut base = File::open(&a[1])?;
    let mut changes = File::open(&a[2])?;
    let mut out = BufWriter::new(File::create_new(&a[3])?);
    let mut left = base.metadata()?.len();
    let mut n = changes.metadata()?.len();
    assert!(left % 20 == 0 && n % 20 == 0);
    let mut block = vec![0u8; 20 * 32768];
    let (mut pos, mut end) = (0, 0);
    let mut key = [0; 20];
    let mut prev = None;
    let mut delta = std::io::BufReader::new(&mut changes);
    while n != 0 {
        delta.read_exact(&mut key)?;
        n -= 20;
        assert!(prev.map_or(true, |p| p < key));
        prev = Some(key);
        loop {
            if pos == end {
                if left == 0 {
                    out.write_all(&key)?;
                    break;
                }
                end = left.min(block.len() as u64) as usize;
                left -= end as u64;
                base.read_exact(&mut block[..end])?;
                pos = 0;
            }
            if block[end - 20..end] < key[..] {
                pos = end;
                continue;
            }
            while block[pos..pos + 20] < key[..] {
                pos += 20
            }
            if block[pos..pos + 20] != key[..] {
                out.write_all(&key)?
            }
            break;
        }
    }
    out.flush()?;
    out.get_ref().sync_all()
}
