// Offline EIP-1186 replay; include the tested R5 verifier without altering its checks.
include!("verify.rs");
use serde_json::{json, Value as J};
use std::{
    collections::HashSet,
    io::{self, BufRead, Read, Write},
};
#[link(name = "z")]
extern "C" {
    fn compress2(dst: *mut u8, len: *mut usize, src: *const u8, n: usize, level: i32) -> i32;
}
fn b64(a: &[u8]) -> String {
    let t = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut b = Vec::with_capacity(a.len().div_ceil(3) * 4);
    for c in a.chunks(3) {
        let n = (c[0] as usize) << 16
            | (c.get(1).copied().unwrap_or(0) as usize) << 8
            | c.get(2).copied().unwrap_or(0) as usize;
        for i in 0..4 {
            b.push(if i > c.len() {
                b'='
            } else {
                t[(n >> (18 - i * 6)) & 63]
            })
        }
    }
    String::from_utf8(b).unwrap()
}
fn enc(s: &[u8], list: bool, v: &mut Vec<u8>) {
    let k = if list { 192 } else { 128 };
    let n = s.len();
    if !list && n == 1 && s[0] < 128 {
        v.push(s[0]);
        return;
    }
    if n < 56 {
        v.push(k + n as u8)
    } else {
        let a = n.to_be_bytes();
        let j = a.iter().position(|x| *x > 0).unwrap();
        v.push(k + 55 + (a.len() - j) as u8);
        v.extend(&a[j..]);
    }
    v.extend(s)
}
fn bin(j: &J) -> Vec<u8> {
    const fn lut() -> [u8; 256] {
        let mut r = [255; 256];
        let mut i = 0;
        while i < 10 {
            r[48 + i] = i as u8;
            i += 1
        }
        i = 0;
        while i < 6 {
            r[65 + i] = 10 + i as u8;
            r[97 + i] = 10 + i as u8;
            i += 1
        }
        r
    }
    static DIGITS: [u8; 256] = lut();
    let s = j.as_str().unwrap().strip_prefix("0x").unwrap().as_bytes();
    assert_eq!(s.len() % 2, 0);
    let mut invalid = 0;
    let mut b = Vec::with_capacity(s.len() / 2);
    for c in s.chunks_exact(2) {
        let hi = DIGITS[c[0] as usize];
        let lo = DIGITS[c[1] as usize];
        invalid |= hi | lo;
        b.push((hi << 4) | lo)
    }
    assert!(invalid < 16);
    b
}
fn qty(s: &[u8]) -> String {
    assert!(s.len() <= 32 && s.first() != Some(&0));
    if s.is_empty() {
        return "0x0".into();
    }
    format!("0x{}", hex::encode(s).trim_start_matches('0'))
}
struct Pack {
    unique: HashSet<Vec<u8>>,
    body: Vec<u8>,
    expected: Vec<u8>,
}
impl Pack {
    fn path(&mut self, root: &[u8], key: &[u8], nodes: &J) -> Vec<u8> {
        let mut path = Vec::new();
        let a = nodes.as_array().unwrap();
        assert!(a.len() <= 65);
        for j in a {
            let raw = bin(j);
            assert!(raw[0] >= 192);
            enc(&raw, false, &mut path);
            if !self.unique.contains(&raw) {
                enc(&raw, false, &mut self.body);
                self.unique.insert(raw);
            }
        }
        let cache = Cache::new();
        let mut w = Walk {
            old: &cache,
            new: Cache::new(),
            seen: HashMap::new(),
            stream: &path,
        };
        let val = w.lookup(&[], root, key);
        assert!(w.stream.is_empty());
        self.expected.extend((val.len() as u32).to_le_bytes());
        self.expected.extend(&val);
        val
    }
}
fn verify(row: &J) -> J {
    assert!(row["chain"] == 1875 && row["afterChain"] == 1875);
    let h = &row["header"];
    assert!(h == &row["after"] && h["number"] == row["tag"] && bin(&h["hash"]).len() == 32);
    let tag = h["number"].as_str().unwrap();
    assert_eq!(
        format!(
            "0x{:x}",
            u64::from_str_radix(tag.strip_prefix("0x").unwrap(), 16).unwrap()
        ),
        tag
    );
    let root = bin(&h["stateRoot"]);
    assert_eq!(root.len(), 32);
    let panel = &row["panel"];
    let p = serde_json::to_vec(panel).unwrap();
    let req: Vec<(String, Vec<u64>)> = serde_json::from_slice(&p).unwrap();
    let acc = row["accounts"].as_array().unwrap();
    assert!((1..=64).contains(&req.len()) && req.len() == acc.len());
    let mut pack = Pack {
        body: vec![],
        expected: vec![],
        unique: HashSet::new(),
    };
    let mut addrs = HashSet::new();
    let mut vals = vec![];
    let mut ans = vec![];
    for ((addr, keys), a) in req.iter().zip(acc) {
        let key = bin(&a["address"]);
        assert_eq!(key.len(), 20);
        assert_eq!(format!("0x{}", hex::encode(&key)), *addr);
        assert!(
            addrs.insert(addr)
                && keys.len() <= 8
                && keys.iter().collect::<HashSet<_>>().len() == keys.len()
        );
        let slots = a["storageProof"].as_array().unwrap();
        assert_eq!(keys.len(), slots.len());
        let v = pack.path(&root, &key, &a["accountProof"]);
        ans.push(hex::encode(&v));
        if v.is_empty() {
            assert!(
                keys.is_empty()
                    && a["nonce"] == "0x0"
                    && a["balance"] == "0x0"
                    && bin(&a["storageHash"]) == hash(&[128])
                    && bin(&a["codeHash"]) == hash(&[])
            );
            vals.push(
                json!({"address":addr,"exists":false,"balance":null,"nonce":null,"slots":[]}),
            );
            continue;
        }
        let f = fields(&v);
        assert!(
            f.len() == 4
                && a["nonce"] == qty(f[0])
                && a["balance"] == qty(f[1])
                && bin(&a["storageHash"]) == f[2]
                && bin(&a["codeHash"]) == f[3]
        );
        let mut ss = vec![];
        for (idx, s) in keys.iter().zip(slots) {
            assert!(
                *idx < 1 << 53
                    && u64::from_str_radix(
                        s["key"].as_str().unwrap().strip_prefix("0x").unwrap(),
                        16
                    )
                    .unwrap()
                        == *idx
            );
            let mut k = [0; 32];
            k[24..].copy_from_slice(&idx.to_be_bytes());
            let raw = pack.path(f[2], &k, &s["proof"]);
            ans.push(hex::encode(&raw));
            let z = if raw.is_empty() {
                "0x0".into()
            } else {
                let mut rest = &raw[..];
                let n = item(&mut rest, false);
                assert!(rest.is_empty() && !n.is_empty());
                qty(n)
            };
            assert_eq!(s["value"], z);
            ss.push(json!({"key":format!("0x{:x}",idx),"value":z}))
        }
        vals.push(json!({"address":addr,"exists":true,"balance":a["balance"],"nonce":a["nonce"],"slots":ss}));
    }
    let mut raw = vec![];
    enc(&pack.body, true, &mut raw);
    assert!(raw.len() < 1048576);
    let mut packet = vec![80];
    packet.extend(hash(&p));
    packet.extend(&root);
    let mut len = raw.len() + raw.len() / 100 + 128;
    packet.resize(65 + len, 0);
    // Linux LP64. compress2 writes at most the supplied capacity, no retained pointers.
    assert_eq!(
        unsafe {
            compress2(
                packet[65..].as_mut_ptr(),
                &mut len,
                raw.as_ptr(),
                raw.len(),
                6,
            )
        },
        0
    );
    packet.truncate(65 + len);
    assert!(packet.len() < 1048576);
    for _ in 0..2 {
        assert_eq!(Reader::default().decode(&packet, &root, &p), pack.expected)
    }
    json!({"answers":ans,"packet":b64(&packet),"panelBytes":p.len(),"values":vals,"status":"root-verified"})
}

fn process(b: &[u8]) -> Vec<u8> {
    if b.len() > 2097152 || b.last() != Some(&10) {
        return b"{\"error\":\"framing\"}\n".to_vec();
    }
    let r = std::panic::catch_unwind(|| verify(&serde_json::from_slice(b).unwrap()))
        .unwrap_or_else(|_| json!({"error":"invalid"}));
    let mut out = serde_json::to_vec(&r).unwrap();
    out.push(10);
    out
}
fn main() {
    use std::sync::mpsc::sync_channel;
    std::panic::set_hook(Box::new(|_| {}));
    let n: usize = std::env::args()
        .nth(1)
        .unwrap_or_else(|| "1".into())
        .parse()
        .unwrap();
    assert!((1..=8).contains(&n));
    let mut senders = vec![];
    let mut receivers = vec![];
    let mut workers = vec![];
    for _ in 0..n {
        let (tx, rx) = sync_channel::<Vec<u8>>(1);
        let (done, out) = sync_channel::<Vec<u8>>(1);
        senders.push(tx);
        receivers.push(out);
        workers.push(std::thread::spawn(move || {
            for b in rx {
                if done.send(process(&b)).is_err() {
                    break;
                }
            }
        }));
    }
    let writer = std::thread::spawn(move || {
        let mut o = io::BufWriter::new(io::stdout().lock());
        for ch in receivers.iter().cycle() {
            match ch.recv() {
                Ok(v) => {
                    o.write_all(&v).unwrap();
                    o.flush().unwrap()
                }
                Err(_) => break,
            }
        }
    });
    let mut input = io::stdin().lock();
    for tx in senders.iter().cycle() {
        let mut b = Vec::new();
        if input
            .by_ref()
            .take(2097153)
            .read_until(b'\n', &mut b)
            .unwrap()
            == 0
        {
            break;
        }
        let bad = b.len() > 2097152 || b.last() != Some(&10);
        if tx.send(b).is_err() || bad {
            break;
        }
    }
    drop(senders);
    for worker in workers {
        worker.join().unwrap()
    }
    writer.join().unwrap();
}
