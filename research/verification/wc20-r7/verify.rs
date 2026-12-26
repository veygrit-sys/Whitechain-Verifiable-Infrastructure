// Offline research reader. Malformed inputs abort the test instance.
use std::collections::HashMap;
use tiny_keccak::{Hasher, Keccak};
fn hash(b: &[u8]) -> [u8; 32] {
    let mut k = Keccak::v256();
    k.update(b);
    let mut h = [0; 32];
    k.finalize(&mut h);
    h
}
fn same(a: &[u8], b: &[u8]) -> bool {
    assert_eq!(a.len(), 32);
    assert_eq!(b.len(), 32);
    #[cfg(all(target_arch = "wasm32", target_feature = "simd128"))]
    unsafe {
        use std::arch::wasm32::*;
        return [0, 16].iter().all(|&i| {
            !v128_any_true(v128_xor(
                v128_load(a.as_ptr().add(i).cast()),
                v128_load(b.as_ptr().add(i).cast()),
            ))
        });
    }
    #[cfg(not(all(target_arch = "wasm32", target_feature = "simd128")))]
    {
        a == b
    }
}
fn take<'a>(s: &mut &'a [u8], n: usize) -> &'a [u8] {
    let (a, b) = s.split_at(n);
    *s = b;
    a
}
fn item<'a>(s: &mut &'a [u8], list: bool) -> &'a [u8] {
    let t = s[0];
    assert_eq!(t >= 192, list);
    if t < 128 {
        return take(s, 1);
    }
    take(s, 1);
    let mut n = (t - if list { 192 } else { 128 }) as usize;
    if n >= 56 {
        assert!(n <= 59 && s[0] != 0);
        n = take(s, n - 55)
            .iter()
            .fold(0usize, |a, &b| a * 256 + b as usize);
        assert!(n >= 56)
    }
    let x = take(s, n);
    assert!(list || n != 1 || x[0] >= 128);
    x
}
fn fields(b: &[u8]) -> Vec<&[u8]> {
    let mut s = b;
    let mut x = item(&mut s, true);
    assert!(s.is_empty());
    let mut v = Vec::with_capacity(17);
    while !x.is_empty() {
        assert!(v.len() < 17);
        v.push(item(&mut x, false))
    }
    v
}
fn restore(t: &[u8], old: Option<&Vec<u8>>) -> Vec<u8> {
    if t.is_empty() {
        return old.unwrap().clone();
    }
    if t[0] != 1 {
        return t.to_vec();
    }
    let a = fields(old.unwrap());
    assert!(a.len() == 17 && a[16].is_empty());
    let mask = u16::from_be_bytes([t[1], t[2]]);
    let live = u16::from_be_bytes([t[3], t[4]]);
    assert!(mask != 0 && live & !mask == 0);
    let mut tail = &t[5..];
    let mut body = Vec::with_capacity(530);
    for i in 0..16 {
        let v = if mask >> i & 1 == 0 {
            a[i]
        } else if live >> i & 1 == 1 {
            take(&mut tail, 32)
        } else {
            &[]
        };
        if v.is_empty() {
            body.push(128)
        } else {
            assert_eq!(v.len(), 32);
            body.push(160);
            body.extend(v)
        }
    }
    assert!(tail.is_empty());
    body.push(128);
    let n = body.len();
    let mut r = if n < 56 {
        vec![192 + n as u8]
    } else if n < 256 {
        vec![248, n as u8]
    } else {
        vec![249, (n >> 8) as u8, n as u8]
    };
    r.extend(body);
    r
}
use std::rc::Rc;
struct Node {
    bytes: Vec<u8>,
    digest: [u8; 32],
}
type Cache = HashMap<(Vec<u8>, Vec<u8>), Rc<Node>>;
struct Walk<'a> {
    old: &'a Cache,
    new: Cache,
    seen: HashMap<Vec<u8>, Rc<Node>>,
    stream: &'a [u8],
}
impl Walk<'_> {
    fn lookup(&mut self, space: &[u8], root: &[u8], key: &[u8]) -> Vec<u8> {
        let mut trail = [0; 64];
        for (i, b) in hash(key).iter().enumerate() {
            trail[2 * i] = b >> 4;
            trail[2 * i + 1] = b & 15
        }
        let mut p = root.to_vec();
        let mut d = 0;
        if same(&p, &hash(&[128])) {
            return vec![];
        }
        for _ in 0..65 {
            let label = (space.to_vec(), trail[..d].to_vec());
            if !self.seen.contains_key(&p) {
                let tok = item(&mut self.stream, false);
                let old = self.old.get(&label);
                let raw = if tok.is_empty() {
                    Rc::clone(old.unwrap())
                } else {
                    let bytes = restore(tok, old.map(|n| &n.bytes));
                    Rc::new(Node {
                        digest: node_digest(&bytes),
                        bytes,
                    })
                };
                assert!(same(&raw.digest, &p));
                self.seen.insert(p.clone(), raw);
            }
            let node = &self.seen[&p];
            let raw = &node.bytes;
            assert!(d == 0 || raw.len() >= 32);
            self.new.insert(label, node.clone());
            let a = fields(raw);
            if a.len() == 17 {
                assert!(d < 64 && a[16].is_empty());
                p = a[trail[d] as usize].to_vec();
                if p.is_empty() {
                    return vec![];
                }
                d += 1;
                continue;
            }
            assert_eq!(a.len(), 2);
            let tag = a[0][0] >> 4;
            assert!(tag <= 3 && (tag & 1 == 1 || a[0][0] & 15 == 0));
            let k = 2 - (tag % 2) as usize;
            let end = d + 2 * a[0].len() - k;
            assert!(end <= 64);
            let matched = (k..2 * a[0].len())
                .all(|i| trail[d + i - k] == (a[0][i / 2] >> (4 - 4 * (i % 2))) & 15);
            if tag >= 2 {
                assert!(end == 64 && !a[1].is_empty());
                return if matched { a[1].to_vec() } else { vec![] };
            }
            assert!(end > d);
            if !matched {
                return vec![];
            }
            d = end;
            p = a[1].to_vec();
        }
        panic!()
    }
}
#[derive(Default)]
pub struct Reader(Cache);
impl Reader {
    pub fn decode(&mut self, b: &[u8], root: &[u8], panel: &[u8]) -> Vec<u8> {
        assert!(
            b.len() < 1048576
                && b[0] == 80
                && same(&b[1..33], &hash(panel))
                && same(&b[33..65], root)
        );
        let requests: Vec<(String, Vec<u64>)> = serde_json::from_slice(panel).unwrap();
        assert_eq!(serde_json::to_vec(&requests).unwrap(), panel);
        use miniz_oxide::inflate::{
            core::{decompress, inflate_flags::*, DecompressorOxide},
            TINFLStatus,
        };
        let mut inflater = Box::<DecompressorOxide>::default();
        let mut data = vec![0u8; (2 * b.len()).min(1048576)];
        let mut off = 65;
        let mut pos = 0;
        loop {
            let (s, i, o) = decompress(
                &mut inflater,
                &b[off..],
                &mut data,
                pos,
                TINFL_FLAG_PARSE_ZLIB_HEADER | TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF,
            );
            off += i;
            pos += o;
            if s == TINFLStatus::Done {
                assert_eq!(off, b.len());
                data.truncate(pos);
                break;
            }
            assert!(s == TINFLStatus::HasMoreOutput && data.len() < 1048576);
            data.resize((2 * data.len()).min(1048576), 0);
        }
        let mut s = &data[..];
        let mut w = Walk {
            old: &self.0,
            new: Cache::new(),
            seen: HashMap::new(),
            stream: item(&mut s, true),
        };
        assert!(s.is_empty());
        let mut out = vec![];
        let mut push = |v: &[u8]| {
            out.extend((v.len() as u32).to_le_bytes());
            out.extend(v)
        };
        for (addr, slots) in requests {
            let a = hex::decode(addr.strip_prefix("0x").unwrap()).unwrap();
            assert_eq!(a.len(), 20);
            let acc = w.lookup(&[], root, &a);
            push(&acc);
            if acc.is_empty() {
                assert!(slots.is_empty());
                continue;
            }
            let f = fields(&acc);
            assert!(
                f.len() == 4
                    && f[2].len() == 32
                    && f[3].len() == 32
                    && f[..2].iter().all(|x| x.first() != Some(&0))
            );
            for i in slots {
                let mut k = [0; 32];
                k[24..].copy_from_slice(&i.to_be_bytes());
                let v = w.lookup(&a, f[2], &k);
                if !v.is_empty() {
                    let mut z = &v[..];
                    let n = item(&mut z, false);
                    assert!(z.is_empty() && n.len() <= 32 && n[0] != 0)
                }
                push(&v)
            }
        }
        assert!(w.stream.is_empty());
        self.0 = w.new;
        out
    }
}
#[cfg(target_arch = "wasm32")]
mod wasm {
    use super::*;
    thread_local! {static R:std::cell::RefCell<Reader>=Default::default();}
    static mut BUF: [u8; 131072] = [0; 131072];
    #[no_mangle]
    pub fn ptr() -> *mut u8 {
        &raw mut BUF as *mut u8
    }
    #[no_mangle]
    pub unsafe fn run(n: usize, m: usize) -> usize {
        assert!(n <= 65536 && m <= 65536 && n + m + 32 <= 131072);
        let b = std::slice::from_raw_parts(ptr(), 32 + n + m);
        let out = R.with(|r| {
            r.borrow_mut()
                .decode(&b[32 + n..], &b[..32], &b[32..32 + n])
        });
        assert!(out.len() <= 131072);
        std::ptr::copy_nonoverlapping(out.as_ptr(), ptr(), out.len());
        out.len()
    }
}

// Each worker owns a bounded direct-mapped byte cache. The index is only
// a hint. A digest can be reused only after checking all bytes.
thread_local! {static NODES:std::cell::RefCell<Vec<(Vec<u8>,[u8;32])>> =
std::cell::RefCell::new(vec![(Vec::new(),[0;32]);128]);}
fn node_digest(b: &[u8]) -> [u8; 32] {
    if b.len() < 64 || b.len() > 576 {
        return hash(b);
    }
    let tag =
        (usize::from(b[9]) ^ usize::from(b[24]) ^ usize::from(b[b.len() - 9]) ^ b.len()) & 127;
    NODES.with(|table| {
        let mut t = table.borrow_mut();
        let (prev, v) = &mut t[tag];
        if &prev[..] != b {
            *v = hash(b);
            prev.clear();
            prev.extend_from_slice(b);
        }
        *v
    })
}
