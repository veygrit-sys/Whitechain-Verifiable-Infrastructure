use std::io::{Read, Write};
fn main() {
    let mut r = wcstream::Reader::default();
    let mut f = std::io::stdin().lock();
    let mut o = std::io::BufWriter::new(std::io::stdout().lock());
    let mut buf = Vec::new();
    loop {
        let mut h = [0; 40];
        if f.read(&mut h[..1]).unwrap() == 0 {
            break;
        }
        f.read_exact(&mut h[1..]).unwrap();
        let n = u32::from_le_bytes(h[..4].try_into().unwrap()) as usize;
        let m = u32::from_le_bytes(h[4..8].try_into().unwrap()) as usize;
        assert!(n < 65536 && m < 1048576);
        buf.resize(n + m, 0);
        f.read_exact(&mut buf).unwrap();
        o.write_all(&r.decode(&buf[n..], &h[8..], &buf[..n]))
            .unwrap()
    }
    o.flush().unwrap()
}
