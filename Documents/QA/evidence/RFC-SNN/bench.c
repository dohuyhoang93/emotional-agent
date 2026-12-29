#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <math.h>
typedef struct { int post; float w, last; unsigned char d; } Syn;
int main(){ int N=20000,K=1000,T=200; Syn*s=malloc(sizeof(Syn)*(size_t)N*K); float*v=calloc(N,4); int*last=calloc(N,4);
 srand(1); for(size_t i=0;i<(size_t)N*K;i++){ s[i].post=rand()%N; s[i].w=(rand()%100)*2e-4f; s[i].d=1+rand()%20; s[i].last=0; }
 int *fired=calloc((size_t)32*(N/100),4); float lk[51]; for(int i=0;i<51;i++) lk[i]=powf(0.9f,i);
 struct timespec a,b; clock_gettime(CLOCK_MONOTONIC,&a); long ev=0; int F=N/100;
 for(int t=0;t<T;t++){ for(int j=0;j<F;j++) fired[(t%32)*F+j]=rand()%N;
   for(int d=1;d<=20 && d<=t;d++) for(int j=0;j<F;j++){ int pre=fired[((t-d)%32)*F+j]; Syn*r=s+(size_t)pre*K;
       for(int k=0;k<K;k++) if(r[k].d==d){ int p=r[k].post; int gap=t-last[p]; if(gap>50)gap=50; v[p]=v[p]*lk[gap]+r[k].w; last[p]=t; r[k].last=t; ev++; } } }
 clock_gettime(CLOCK_MONOTONIC,&b); double dt=b.tv_sec-a.tv_sec+(b.tv_nsec-a.tv_nsec)*1e-9;
 printf("C 1 lõi (N=%d,K=%d): %.0f triệu sự kiện/s, %.0f MB synapse (v0=%f)\n",N,K,ev/dt/1e6,(double)N*K*sizeof(Syn)/1e6,v[0]); }
