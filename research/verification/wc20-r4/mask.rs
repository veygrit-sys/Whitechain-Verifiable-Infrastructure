include!("verify.rs");
fn main() {
    let mut old = vec![249, 2, 17];
    for i in 1..=16 {
        old.push(160);
        old.extend([i; 32]);
    }
    old.push(128);
    let mut out = Vec::new();
    for mask in 0..=65535u16 {
        let live = mask & 0xaaaa;
        let mut t = vec![1];
        t.extend(mask.to_be_bytes());
        t.extend(live.to_be_bytes());
        for i in 0..16 {
            if live >> i & 1 == 1 {
                t.extend([33 + i; 32]);
            }
        }
        if mask == 0 {
            t.clear()
        }
        let raw = restore(&t, Some(&old));
        let vals = fields(&raw);
        assert_eq!(vals.len(), 17);
        assert!(vals[16].is_empty());
        for v in &vals[..16] {
            let b = v.first().copied().unwrap_or(0);
            assert!(v.is_empty() || *v == [b; 32]);
            out.push(b)
        }
    }
    std::io::Write::write_all(&mut std::io::stdout(), &out).unwrap()
}
