// Directed, fixed-point Horner sums. All inputs are from coeff.py.
#include <cstdint>
#include <cmath>
#include <vector>
extern "C" int bins(const int32_t *a,int m,int q,int64_t w,double *out){
 using I=__int128;
 const I Q=I(1)<<55;
 if(m<=0||m>4000||q<=0||q>9409||w<=0||w>=Q)return 1;
 std::vector<I> v(q);
 for(int j=m-1;j>=0;--j) for(int r=0;r<q;++r){
  int k=j*q+r+1;I u=I(a[k])*Q;
  if(std::abs(double(a[k]))>2.*k)return 2;
  I z=v[r]*w;
  v[r]=(z>=0?z/Q:-((-z+Q-1)/Q))+(u>=0?u/k:-((-u+k-1)/k));
 }
 for(int r=0;r<q;++r)out[r]=std::ldexp(double(v[r]),-55);
 return 0;
}
