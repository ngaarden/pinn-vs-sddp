// g++ -O3 -march=native -fopenmp -shared -static -DNN=.. -DLEN=.. -DFRI=.. -DR=double -o vegg_*.dll vegg_cpu.cpp
#include <cmath>
#include "fp_vegg.h"
extern "C" __declspec(dllexport) void fordelN(long N,const R*h,const R*dp,const R*W,const R*l,const R*m,const R*e,const R*eb,const R*ub,const R*P,R g,R*o,R*u,int*it,int nt){
  #pragma omp parallel for num_threads(nt) schedule(dynamic,64)
  for(long k=0;k<N;k++) it[k]=fordel(h+k*NN,dp+k*NN,W+k*NN,l+k*NN,m+k*NN,e,eb,ub,P[k],g,o+k*NN,u+k*NN);}
