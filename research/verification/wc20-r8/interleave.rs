mod runs {
    include!("index.rs");
    pub fn combine(a:&str,b:&str,c:&str) ->std::io::Result<()>{
        merge(&[a.into(),b.into()],std::path::Path::new(c))
    }
}
fn main()->std::io::Result<()>{
 let a:Vec<_>=std::env::args().collect();
 runs::combine(&a[1],&a[2],&a[3])
}
