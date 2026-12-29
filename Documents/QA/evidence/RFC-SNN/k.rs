#[derive(Clone,Copy)] struct Syn{post:u32,w:f32,last:f32,d:u8}
fn rnd(s:&mut u64)->u64{*s^=*s<<13;*s^=*s>>7;*s^=*s<<17;*s}
fn main(){let(n,k,t_max)=(20000usize,1000usize,200usize);let mut r=1u64;
 let mut s:Vec<Syn>=(0..n*k).map(|_|Syn{post:(rnd(&mut r)%n as u64)as u32,w:(rnd(&mut r)%100)as f32*2e-4,last:0.0,d:1+(rnd(&mut r)%20)as u8}).collect();
 let mut v=vec![0f32;n];let mut last=vec![0usize;n];let f=n/100;let mut fired=vec![0usize;32*f];
 let lk:Vec<f32>=(0..51).map(|i|0.9f32.powi(i)).collect();let t0=std::time::Instant::now();let mut ev=0u64;
 for t in 0..t_max{for j in 0..f{fired[(t%32)*f+j]=(rnd(&mut r)%n as u64)as usize;}
  for d in 1..=20.min(t){for j in 0..f{let pre=fired[((t-d)%32)*f+j];for x in &mut s[pre*k..(pre+1)*k]{if x.d as usize==d{let p=x.post as usize;let g=(t-last[p]).min(50);v[p]=v[p]*lk[g]+x.w;last[p]=t;x.last=t as f32;ev+=1;}}}}}
 println!("Rust: {:.0} triệu sự kiện/s (v0={})",ev as f64/t0.elapsed().as_secs_f64()/1e6,v[0]);}
