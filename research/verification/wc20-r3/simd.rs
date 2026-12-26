use std::arch::wasm32::*;
static mut DATA:[u8;131072]=[0;131072];
#[no_mangle] pub fn ptr()->*mut u8 { &raw mut DATA as *mut u8 }
#[no_mangle] #[target_feature(enable="simd128")]
pub unsafe fn equal(n:usize)->i32 {
 if n>65536 {return -1}
 let a=ptr();let b=a.add(65536);
 let mut i=0;
 while i+16<=n {
  if v128_any_true(v128_xor(v128_load(a.add(i).cast()),v128_load(b.add(i).cast()))) {return 0}
  i+=16;
 }
 while i<n {if *a.add(i)!=*b.add(i){return 0} i+=1;}
 1
}
