use std::io::{self, BufReader, BufWriter, Read, Write};
fn main()->io::Result<()>{
  let mut r=BufReader::with_capacity(8192,io::stdin().lock());
  let mut w=BufWriter::with_capacity(8192,io::stdout().lock());
  let mut b=[0u8;64]; let mut o=[0u8;33];
  loop {
    match r.read(&mut b[..1])? {0=>break,1=>(),_=>unreachable!()}
    r.read_exact(&mut b[1..])?;
    let mut carry=0u128;
    for i in 0..4 {
      let a=u64::from_le_bytes(b[8*i..8*i+8].try_into().unwrap());
      let c=u64::from_le_bytes(b[32+8*i..40+8*i].try_into().unwrap());
      let z=a as u128+c as u128+carry;
      o[8*i..8*i+8].copy_from_slice(&(z as u64).to_le_bytes());
      carry=z>>64;
    }
    o[32]=carry as u8; w.write_all(&o)?;
  } w.flush()
}
