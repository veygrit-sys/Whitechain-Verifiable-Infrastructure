"""Build a second native executable in an isolated directory."""
from pathlib import Path
import shutil,os,subprocess
d=Path('r7/fast')
d.mkdir(exist_ok=True)
for name in ['Cargo.toml','Cargo.lock','native.rs','reader.rs']:shutil.copy(d.parent/name,d/name)
s=Path('r7/verify.rs').read_text()
s=s[:s.index('        use miniz_oxide')] + '''
        let mut data = vec![0u8; (2*b.len()).min(1048576)];
        loop {
            let (mut used,mut produced)=(0usize,0usize);
            // libdeflate's zlib wrapper validates Adler32. Single-owner handle,
            // slice bounds passed explicitly. Free handle even on decode error.
            let rc = unsafe {
                let d=libdeflate_alloc_decompressor();
                assert!(!d.is_null());
                let result=libdeflate_zlib_decompress_ex(d,b[65..].as_ptr(),b.len()-65,
                    data.as_mut_ptr(),data.len(),&mut used,&mut produced);
                libdeflate_free_decompressor(d);
                result
            };
            if rc==0 {
                assert!(used==b.len()-65 && produced<=data.len());
                data.truncate(produced);
                break;
            }
            assert!(rc==3 && data.len()<1048576);
            data.resize((data.len()*2).min(1048576),0);
        }
''' + s[s.index('        let mut s = &data[..];'):] + '''
#[link(name="libdeflate.so.0",kind="dylib",modifiers="+verbatim")]
extern "C" {
 fn libdeflate_alloc_decompressor()->*mut std::ffi::c_void;
 fn libdeflate_free_decompressor(d:*mut std::ffi::c_void);
 fn libdeflate_zlib_decompress_ex(d:*mut std::ffi::c_void,src:*const u8,n:usize,
  dst:*mut u8,cap:usize,used:*mut usize,produced:*mut usize)->std::ffi::c_int;
}
'''
(d/'verify.rs').write_text(s)
subprocess.run(['cargo','build','--locked','--offline','--release','--bin','native'],cwd=d,env=dict(os.environ,RUSTFLAGS='-Ctarget-cpu=native'),check=True)
