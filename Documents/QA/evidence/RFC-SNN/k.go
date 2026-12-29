package main
import ("fmt";"math";"time")
type Syn struct{post uint32; w,last float32; d uint8}
var r uint64=1
func rnd()uint64{r^=r<<13;r^=r>>7;r^=r<<17;return r}
func main(){n,k,T:=20000,1000,200
 s:=make([]Syn,n*k); for i:=range s{p:=uint32(rnd()%uint64(n)); w:=float32(rnd()%100)*2e-4; s[i]=Syn{p,w,0,1+uint8(rnd()%20)}}
 v:=make([]float32,n); last:=make([]int,n); f:=n/100; fired:=make([]int,32*f); var lk [51]float32; for i:=range lk{lk[i]=float32(math.Pow(0.9,float64(i)))}
 t0:=time.Now(); ev:=0
 for t:=0;t<T;t++{for j:=0;j<f;j++{fired[(t%32)*f+j]=int(rnd()%uint64(n))}
  for d:=1;d<=20&&d<=t;d++{for j:=0;j<f;j++{pre:=fired[((t-d)%32)*f+j]; row:=s[pre*k:(pre+1)*k]; for i:=range row{x:=&row[i]; if int(x.d)==d{p:=x.post; g:=t-last[p]; if g>50{g=50}; v[p]=v[p]*lk[g]+x.w; last[p]=t; x.last=float32(t); ev++}}}}}
 fmt.Printf("Go: %.0f triệu sự kiện/s (v0=%f)\n",float64(ev)/time.Since(t0).Seconds()/1e6,v[0])}
