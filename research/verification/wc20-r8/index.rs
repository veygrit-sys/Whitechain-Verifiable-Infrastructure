// Immutable address set for one trusted chain/snapshot. Raw 20-byte records.
use std::{
    cmp::Reverse,
    collections::BinaryHeap,
    fs::File,
    io::{self, BufReader, BufWriter, Read, Seek, SeekFrom, Write},
    path::Path,
};
type Key = [u8; 20];
const CHUNK: usize = 250000;
const FAN: usize = 32;
fn next(r: &mut impl Read) -> io::Result<Option<Key>> {
    let mut k = [0; 20];
    if r.read(&mut k[..1])? == 0 {
        return Ok(None);
    }
    r.read_exact(&mut k[1..])?;
    Ok(Some(k))
}
fn merge(paths: &[std::path::PathBuf], out: &Path) -> io::Result<()> {
    let mut dst = BufWriter::new(File::create_new(out)?);
    let mut readers = vec![];
    let mut heap = BinaryHeap::new();
    for (i, p) in paths.iter().enumerate() {
        let mut r = BufReader::new(File::open(p)?);
        if let Some(k) = next(&mut r)? {
            heap.push(Reverse((k, i)))
        }
        readers.push(r)
    }
    let mut last = None;
    while let Some(Reverse((k, i))) = heap.pop() {
        if Some(k) != last {
            dst.write_all(&k)?;
            last = Some(k)
        }
        if let Some(v) = next(&mut readers[i])? {
            heap.push(Reverse((v, i)))
        }
    }
    dst.flush()?;
    dst.get_ref().sync_all()
}
fn build(mut src: impl Read, dir: &Path) -> io::Result<()> {
    std::fs::create_dir(dir)?;
    let mut paths = vec![];
    let mut total = 0u64;
    loop {
        let mut v = Vec::with_capacity(CHUNK);
        while v.len() < CHUNK {
            if let Some(k) = next(&mut src)? {
                v.push(k)
            } else {
                break;
            }
        }
        if v.is_empty() {
            break;
        }
        total += v.len() as u64;
        v.sort_unstable();
        v.dedup();
        let p = dir.join(format!("0-{}", paths.len()));
        let mut w = BufWriter::new(File::create_new(&p)?);
        for k in v {
            w.write_all(&k)?
        }
        w.flush()?;
        paths.push(p)
    }
    let mut level = 1;
    while paths.len() > FAN {
        let mut dst = vec![];
        for (i, g) in paths.chunks(FAN).enumerate() {
            let p = dir.join(format!("{level}-{i}"));
            merge(g, &p)?;
            dst.push(p);
            for f in g {
                std::fs::remove_file(f)?
            }
        }
        paths = dst;
        level += 1;
    }
    let tmp = dir.join("pending");
    merge(&paths, &tmp)?;
    for f in paths {
        std::fs::remove_file(f)?
    }
    let len = tmp.metadata()?.len();
    std::fs::rename(tmp, dir.join("keys"))?;
    eprintln!("read={total} distinct={} bytes={len}", len / 20);
    Ok(())
}
pub struct Snapshot {
    file: File,
    pub count: u64,
}
impl Snapshot {
    pub fn open(path: &Path) -> io::Result<Self> {
        let file = File::open(path)?;
        let len = file.metadata()?.len();
        if len % 20 != 0 {
            return Err(io::ErrorKind::InvalidData.into());
        }
        Ok(Self {
            file,
            count: len / 20,
        })
    }
    pub fn contains(&mut self, k: Key) -> io::Result<bool> {
        let (mut l, mut r) = (0, self.count);
        while l < r {
            let m = l + (r - l) / 2;
            self.file.seek(SeekFrom::Start(m * 20))?;
            let mut x = [0; 20];
            self.file.read_exact(&mut x)?;
            if k == x {
                return Ok(true);
            }
            if k < x {
                r = m
            } else {
                l = m + 1
            }
        }
        Ok(false)
    }
    pub fn panels(
        &mut self,
        start: u64,
        mut accept: impl FnMut(u64, &[Key]) -> io::Result<()>,
    ) -> io::Result<()> {
        if start > self.count {
            return Err(io::ErrorKind::InvalidInput.into());
        }
        self.file.seek(SeekFrom::Start(start * 20))?;
        let mut input = BufReader::new(&self.file);
        let mut offset = start;
        let mut buf = [[0; 20]; 64];
        while offset < self.count {
            let size = (self.count - offset).min(64) as usize;
            for k in &mut buf[..size] {
                input.read_exact(k)?
            }
            accept(offset, &buf[..size])?;
            offset += size as u64
        }
        Ok(())
    }
}
fn fixture(i: u64) -> Key {
    let mut k = [0; 20];
    k[..12].copy_from_slice(b"WC8-fixture!");
    k[12..].copy_from_slice(&i.to_be_bytes());
    k
}
fn main() -> io::Result<()> {
    let a: Vec<_> = std::env::args().collect();
    let dir = Path::new(&a[2]);
    if a[1] == "build" {
        return build(io::stdin().lock(), dir);
    }
    let n: u64 = a[3].parse().unwrap();
    if a[1] == "fixture" {
        let mut out = BufWriter::new(io::stdout().lock());
        for i in (0..n).rev() {
            out.write_all(&fixture(i))?
        }
        if n > 0 {
            out.write_all(&fixture(n - 1))?
        }
        return out.flush();
    }
    assert_eq!(a[1], "test");
    let mut s = Snapshot::open(&dir.join("keys"))?;
    assert_eq!(n, s.count);
    let mut seen = 0;
    let mut batches = 0;
    let split = n / 128 * 64;
    for start in [0, split] {
        if start == 0 && split == 0 && seen != 0 {
            break;
        }
        let r = s.panels(start, |off, v| {
            if start == 0 && split > 0 && off == split {
                return Err(io::ErrorKind::Interrupted.into());
            }
            assert_eq!(off, seen);
            for &k in v {
                assert_eq!(k, fixture(seen));
                seen += 1
            }
            batches += 1;
            Ok(())
        });
        if start == 0 && split > 0 {
            assert_eq!(r.unwrap_err().kind(), io::ErrorKind::Interrupted)
        } else {
            r?
        }
    }
    assert_eq!(seen, n);
    assert!(!s.contains(fixture(n))?);
    for i in (0..n).step_by(9973) {
        assert!(s.contains(fixture(i))?)
    }
    assert!(s.panels(n + 1, |_, _| Ok(())).is_err());
    println!("seen={seen} panels={batches} resumed_at={split}");
    Ok(())
}
