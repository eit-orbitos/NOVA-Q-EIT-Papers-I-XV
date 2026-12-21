// Independent verification of the split-prime products using paired +/- 13 multiples.
// Input: a prime q, the chosen eigenvalue w mod q, P=(x,y), U=(u,v),
// then a 3465x3465 periodic mask supplied as three small tables.
#include <iostream>
#include <vector>
#include <array>
#include <cstdint>
#include <stdexcept>
using Z=uint64_t;
Z q;
void need(bool ok){ if(!ok) throw std::runtime_error("bad witness"); }
Z mul(Z a,Z b){return (__uint128_t)a*b%q;}
Z sq(Z z){return mul(z,z);}
Z cube(Z z){return mul(sq(z),z);}
Z sub(Z a,Z b){return a<b?q+a-b:a-b;}
Z plus(Z a,Z b){return a+b>=q?a+b-q:a+b;}
Z inv(Z a){
 need(a!=0);
 Z r=1;
 for(Z e=q-2;e;e/=2,a=sq(a)) if(e&1)r=mul(r,a);
 return r;
}
struct Pt{Z x=0,y=0;bool o=true;};
Pt add(Pt A,Pt B){
 if(A.o)return B;
 if(B.o)return A;
 if(A.x==B.x&&plus(A.y,B.y)==0)return Pt{};
 Z h=A.x==B.x?mul(mul(3,sq(A.x)),inv(plus(A.y,A.y))):mul(sub(A.y,B.y),inv(sub(A.x,B.x)));
 Z x=sub(sub(sq(h),A.x),B.x);
 return Pt{x,sub(mul(h,sub(A.x,x)),A.y),false};
}
Z D17(Z x){
 Z f[11]={0,1,1};
 Z z=cube(x);
 Z y4=sq(mul(4,plus(z,16)));
 f[3]=mul(x,plus(mul(3,z),192));
 f[4]=sub(plus(mul(2,sq(z)),mul(640,z)),4096);
 for(int n=5;n<=10;++n){
  int m=n/2;
  if(n%2==0){
   f[n]=mul(f[m],sub(mul(f[m+2],sq(f[m-1])),mul(f[m-2],sq(f[m+1]))));
  }else{
   Z lhs=mul(f[m+2],cube(f[m])),rhs=mul(f[m-1],cube(f[m+1]));
   if(m%2)rhs=mul(rhs,y4);else lhs=mul(lhs,y4);
   f[n]=sub(lhs,rhs);
  }
 }
 return sub(mul(mul(f[10],cube(f[8])),y4),mul(f[7],cube(f[9])));
}
int main(){
 Z w,x,y,u,v;
 std::cin>>q>>w>>x>>y>>u>>v;
 need(q>4096 && q<(Z(1)<<47));
 const int n=3465;
 std::vector<Pt> aP(n),bW(n),jU(7);
 for(int i=1;i<n;i++){
  aP[i]=add(aP[i-1],Pt{x,y,false});
  bW[i]=add(bW[i-1],Pt{mul(w,x),y,false});
 }
 for(int j=1;j<7;j++)jU[j]=add(jU[j-1],Pt{u,v,false});
 int d[12][12][12]={};
 for(int l:{5,7,11})for(int i=0;i<l;i++)for(int j=0;j<l;j++)std::cin>>d[l][i][j];
 need(bool(std::cin));
 std::array<Z,13> products,counts{};
 products.fill(1);
 for(int a=1;a<n;a+=3)for(int b=0;b<n;b+=3){
  int e=b/3;
  bool unit=true;
  for(int l:{5,7,11}){
   int k=d[l][a%l][b%l];
   if(k<0){unit=false;break;}
   e+=3-k;
  }
  if(!unit)continue;
  int tw=(e%3==0?1:(e%3==1?3:9));
  Pt S=add(aP[a],bW[b]);need(!S.o);
  Z prefix[7]={1},diff[7]={};
  for(int j=1;j<7;j++){
   diff[j]=sub(S.x,jU[j].x);
   prefix[j]=mul(prefix[j-1],diff[j]);
  }
  Z r=inv(prefix[6]);
  for(int j=6;j>=1;j--){
   Z id=mul(prefix[j-1],r);
   r=mul(r,diff[j]);
   for(int sign:{1,-1}){
    Z num=sign==1?sub(S.y,jU[j].y):plus(S.y,jU[j].y);
    Z xx=sub(sub(sq(mul(num,id)),jU[j].x),S.x);
    Z z=D17(xx);need(z!=0);
    int k=(sign*j*tw+130)%13;
    products[k]=mul(products[k],z);counts[k]++;
   }
  }
  need(r==1);
 }
 for(int i=1;i<=12;i++)std::cout<<i<<" "<<counts[i]<<" "<<products[i]<<"\n";
}
