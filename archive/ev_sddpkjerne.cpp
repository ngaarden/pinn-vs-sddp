// Ukeproblem-loeseren er UENDRET (ekte_sddpkjerne.cpp). Her legges bare kuttutvalget (Rask.sett) til i C++, samme regel som python-versjonen.
#include "ekte_sddpkjerne.cpp"
#include <vector>
#include <numeric>
// for hver node k: slaa sammen gjeldende J kutt og nm nye, behold kutt som er aktive i minst en av ns tilstander (flest treff foerst, stabil), hoeyst Jm
extern "C" __declspec(dllexport) void sett_c(int n,int K,int Jm,int nm,int ns,const double*X,double*A,double*B,int*Jn,const double*a,const double*b,int ny,int nt){
  #pragma omp parallel for num_threads(nt) schedule(dynamic,1)
  for(int k=0;k<K;k++){int J=ny?0:Jn[k],T=J+nm;std::vector<double>Aq(T),Bq((size_t)n*T),v(T);std::vector<int>c(T,0),o;double*Ak=A+(size_t)k*Jm,*Bk=B+(size_t)k*n*Jm;
    for(int j=0;j<J;j++){Aq[j]=Ak[j];for(int i=0;i<n;i++)Bq[(size_t)i*T+j]=Bk[(size_t)i*Jm+j];}
    for(int j=0;j<nm;j++){Aq[J+j]=a[(size_t)k*nm+j];for(int i=0;i<n;i++)Bq[(size_t)i*T+J+j]=b[((size_t)k*nm+j)*n+i];}
    for(int s=0;s<ns;s++){double*vp=v.data();const double*ap=Aq.data();for(int j=0;j<T;j++)vp[j]=ap[j];for(int i=0;i<n;i++){double x=X[(size_t)s*n+i];const double*bp=Bq.data()+(size_t)i*T;for(int j=0;j<T;j++)vp[j]+=x*bp[j];}
      int m=0;double mv=vp[0];for(int j=1;j<T;j++)if(vp[j]<mv){mv=vp[j];m=j;}c[m]++;}
    for(int j=0;j<T;j++)if(c[j])o.push_back(j);std::stable_sort(o.begin(),o.end(),[&](int p,int q){return c[p]>c[q];});if((int)o.size()>Jm)o.resize(Jm);
    Jn[k]=(int)o.size();for(size_t q=0;q<o.size();q++){Ak[q]=Aq[o[q]];for(int i=0;i<n;i++)Bk[(size_t)i*Jm+q]=Bq[(size_t)i*T+o[q]];}}
}
