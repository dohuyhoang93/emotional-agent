import random, time, tracemalloc, sys
class Syn:
    __slots__=("pre","post","w","d","last")
    def __init__(s,pre,post,w,d): s.pre,s.post,s.w,s.d,s.last=pre,post,w,d,0.0
class Neu:
    __slots__=("v","last","out")
    def __init__(s): s.v=0.0; s.last=0.0; s.out=[]
def run(N,K):
    tracemalloc.start()
    ns=[Neu() for _ in range(N)]
    for i,n in enumerate(ns):
        n.out=[Syn(i,random.randrange(N),random.random()*0.02,random.randint(1,20)) for _ in range(K)]
    mem=tracemalloc.get_traced_memory()[0]; tracemalloc.stop()
    q=[[] for _ in range(32)]; ev=0
    t0=time.perf_counter()
    for t in range(200):
        for s in q[t%32]:                       # nhận xung: rò + cộng
            n=ns[s.post]; n.v*=0.9**min(t-n.last,50); n.last=t; n.v+=s.w; s.last=t; ev+=1
        q[t%32]=[]
        for i in random.sample(range(N),max(1,N//100)):   # 1% bắn mỗi ms
            for s in ns[i].out: q[(t+s.d)%32].append(s)
    dt=time.perf_counter()-t0
    print(f"object-Python: {ev/dt/1e6:.2f} triệu sự kiện/s, {mem/(N*K):.0f} byte/synapse")
run(2000,200)
