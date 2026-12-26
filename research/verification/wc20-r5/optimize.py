from pathlib import Path
s=Path("r4/verify.rs").read_text()
s=s.replace('type Cache =','struct Node { bytes: Vec<u8>, digest: [u8;32] }\ntype Cache =').replace('Rc<Vec<u8>>','Rc<Node>')
s=s.replace('Rc::new(restore(tok, old.map(Rc::as_ref)))','let bytes = restore(tok, old.map(|n| &n.bytes));\n                    Rc::new(Node {digest: hash(&bytes),bytes})').replace('same(&hash(&raw), &p)','same(&raw.digest, &p)').replace('let raw = &self.seen[&p];','let node = &self.seen[&p];\n            let raw = &node.bytes;').replace('insert(label, raw.clone())','insert(label, node.clone())')
Path("fast/verify.rs").write_text(s)
