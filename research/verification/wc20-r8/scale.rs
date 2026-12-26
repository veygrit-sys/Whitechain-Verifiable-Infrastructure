// Synthetic full-state fixture. Compile beside wc20-r7, using its unmodified walker.
include!("../r7/verify.rs");
use std::{
    fs::File,
    io::{BufWriter, Read, Write},
    path::PathBuf,
    sync::atomic::{AtomicUsize, Ordering},
};
type H = [u8; 32];
type Row = (H, u64);
fn address(i: u64) -> [u8; 20] {
    let mut a = [0; 20];
    a[..12].copy_from_slice(b"WC8-fixture!");
    a[12..].copy_from_slice(&i.to_be_bytes());
    a
}
fn rlp(s: &[u8], list: bool) -> Vec<u8> {
    let k = if list { 192 } else { 128 };
    if !list && s.len() == 1 && s[0] < 128 {
        return s.to_vec();
    }
    let n = s.len();
    assert!(n < 65536);
    let mut b = if n < 56 {
        vec![k + n as u8]
    } else if n < 256 {
        vec![k + 56, n as u8]
    } else {
        vec![k + 57, (n >> 8) as u8, n as u8]
    };
    b.extend_from_slice(s);
    b
}
fn value(i: u64) -> Vec<u8> {
    let x = (i + 1).to_be_bytes();
    let mut b = vec![1];
    b.extend(rlp(&x[x.iter().position(|&v| v != 0).unwrap()..], false));
    for h in [hash(&[128]), hash(&[])] {
        b.push(160);
        b.extend(h)
    }
    rlp(&b, true)
}
fn digit(h: &H, i: usize) -> usize {
    ((h[i / 2] >> if i % 2 == 0 { 4 } else { 0 }) & 15) as usize
}
fn compact(h: &H, s: usize, e: usize, leaf: bool) -> Vec<u8> {
    let mut v = vec![if leaf { 2 } else { 0 }];
    if (e - s) % 2 == 0 {
        v.push(0)
    } else {
        v[0] += 1
    }
    for j in s..e {
        v.push(digit(h, j) as u8)
    }
    v.chunks_exact(2).map(|p| p[0] * 16 + p[1]).collect()
}
struct Tree {
    raw: Vec<u8>,
    children: Vec<Tree>,
    id: Option<u64>,
}
fn branch(h: &[Option<H>; 16]) -> Vec<u8> {
    let mut v = Vec::with_capacity(530);
    for x in h {
        if let Some(d) = x {
            v.push(160);
            v.extend(d)
        } else {
            v.push(128)
        }
    }
    v.push(128);
    rlp(&v, true)
}
fn build(rows: &[Row], d: usize) -> Tree {
    let mut j = d;
    let first = &rows[0].0;
    let last = &rows.last().unwrap().0;
    while j < 64 && digit(first, j) == digit(last, j) {
        j += 1
    }
    let mut children = vec![];
    let mut id = None;
    let raw = if j > d || rows.len() == 1 {
        let mut b = rlp(&compact(first, d, j, rows.len() == 1), false);
        if rows.len() == 1 {
            id = Some(rows[0].1);
            b.extend(rlp(&value(rows[0].1), false))
        } else {
            assert!(j < 64);
            let c = build(rows, j);
            b.extend(rlp(&hash(&c.raw), false));
            children.push(c)
        }
        rlp(&b, true)
    } else {
        let mut h = [None; 16];
        let mut s = 0;
        while s < rows.len() {
            let u = digit(&rows[s].0, d);
            let mut e = s + 1;
            while e < rows.len() && digit(&rows[e].0, d) == u {
                e += 1
            }
            let c = build(&rows[s..e], d + 1);
            h[u] = Some(hash(&c.raw));
            children.push(c);
            s = e
        }
        branch(&h)
    };
    assert!(raw.len() >= 32);
    Tree { raw, children, id }
}
fn hx(v: &[u8]) -> String {
    v.iter().map(|x| format!("{x:02x}")).collect()
}
fn visit(t: &Tree, root: &H, path: &mut Vec<u8>, count: &mut u64, sample: &mut File) {
    let old = path.len();
    path.extend(rlp(&t.raw, false));
    if let Some(i) = t.id {
        let cache = Cache::new();
        let mut w = Walk {
            old: &cache,
            new: Cache::new(),
            seen: HashMap::new(),
            stream: path,
        };
        assert_eq!(w.lookup(&[], root, &address(i)), value(i));
        assert!(w.stream.is_empty());
        if *count < 2 {
            writeln!(sample, "{} {} {}", i, hx(&address(i)), hx(path)).unwrap()
        }
        *count += 1;
    } else {
        for c in &t.children {
            visit(c, root, path, count, sample)
        }
    }
    path.truncate(old);
}
fn par<T: Send>(n: usize, f: impl Fn(usize) -> T + Sync) -> Vec<T> {
    let next = AtomicUsize::new(0);
    let mut r = std::thread::scope(|s| {
        let mut jobs = vec![];
        for _ in 0..n {
            jobs.push(s.spawn(|| {
                let mut v = vec![];
                loop {
                    let i = next.fetch_add(1, Ordering::Relaxed);
                    if i >= 256 {
                        break;
                    }
                    v.push((i, f(i)))
                }
                v
            }))
        }
        jobs.into_iter()
            .flat_map(|j| j.join().unwrap())
            .collect::<Vec<_>>()
    });
    r.sort_unstable_by_key(|x| x.0);
    assert_eq!(r.len(), 256);
    r.into_iter().map(|x| x.1).collect()
}
fn main() {
    let a: Vec<_> = std::env::args().collect();
    let n: u64 = a[1].parse().unwrap();
    let workers: usize = a[2].parse().unwrap();
    assert!((10000..=100_000_000).contains(&n) && (1..=8).contains(&workers));
    let dir = PathBuf::from(&a[3]);
    std::fs::create_dir(&dir).unwrap();
    let file = |i: usize| dir.join(format!("bucket{i}"));
    let now = std::time::Instant::now();
    let mut writers: Vec<_> = (0..256)
        .map(|i| BufWriter::new(File::create_new(file(i)).unwrap()))
        .collect();
    for i in 0..n {
        let h = hash(&address(i));
        let w = &mut writers[h[0] as usize];
        w.write_all(&h).unwrap();
        w.write_all(&i.to_be_bytes()).unwrap()
    }
    for w in &mut writers {
        w.flush().unwrap()
    }
    drop(writers);
    let partition = now.elapsed().as_secs_f64();
    let read = |i: usize| {
        let mut b = vec![];
        File::open(file(i)).unwrap().read_to_end(&mut b).unwrap();
        assert_eq!(b.len() % 40, 0);
        let mut rows: Vec<Row> = b
            .chunks_exact(40)
            .map(|r| {
                (
                    r[..32].try_into().unwrap(),
                    u64::from_be_bytes(r[32..].try_into().unwrap()),
                )
            })
            .collect();
        assert!(rows.len() > 1 && rows.len() <= 500000);
        rows.sort_unstable();
        assert!(rows.windows(2).all(|p| p[0].0 < p[1].0));
        assert!(rows.iter().all(|x| x.0[0] as usize == i && x.1 < n));
        rows
    };
    let roots = par(workers, |i| {
        let r = read(i);
        (hash(&build(&r, 2).raw), r.len())
    });
    let mid: Vec<_> = (0..16)
        .map(|i| branch(&std::array::from_fn(|j| Some(roots[16 * i + j].0))))
        .collect();
    let top = branch(&std::array::from_fn(|i| Some(hash(&mid[i]))));
    let root = hash(&top);
    let built = now.elapsed().as_secs_f64();
    println!(
        "n={n} workers={workers} root={} partition_s={partition:.3} build_s={:.3} max_bucket={}",
        hx(&root),
        built - partition,
        roots.iter().map(|v| v.1).max().unwrap()
    );
    let counts = par(workers, |i| {
        let r = read(i);
        let t = build(&r, 2);
        assert_eq!(hash(&t.raw), roots[i].0);
        let mut p = rlp(&top, false);
        p.extend(rlp(&mid[i / 16], false));
        let mut k = 0;
        let mut f = File::create_new(dir.join(format!("sample{i}"))).unwrap();
        visit(&t, &root, &mut p, &mut k, &mut f);
        assert_eq!(k, r.len() as u64);
        k
    });
    assert_eq!(counts.iter().sum::<u64>(), n);
    println!(
        "verified={n} rebuild_and_verify_s={:.3} total_s={:.3}",
        now.elapsed().as_secs_f64() - built,
        now.elapsed().as_secs_f64()
    );
}
