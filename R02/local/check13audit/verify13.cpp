// C++17. Independent residue check by propagation on six ray generators.
#include <array>
#include <vector>
#include <stdexcept>
#include <iostream>
#include <numeric>
#include <cstdint>
#include <utility>
using Z=uint64_t;
using U=__uint128_t;
constexpr int f=3465, F=f/3;
using Ray=std::pair<int,int>;
Z q;
struct P { Z x=0,y=0; };
bool operator==(P A,P B){return A.x==B.x && A.y==B.y;}
void check(bool x){if(!x)throw std::runtime_error("witness failure");}
Z mul(Z a,Z b){return (U)a*b%q;}
Z sub(Z a,Z b){return (a+q-b)%q;}
Z expm(Z a,Z n,Z m){Z v=1;for(;n;n>>=1){if(n&1)v=(U)v*a%m;a=(U)a*a%m;}return v;}
Z inv(Z a){check(a!=0);Z x=q,y=a,r=0,t=1;while(y){Z h=x/y;Z b=x-h*y;Z w=sub(r,mul(h,t));x=y;y=b;r=t;t=w;}check(x==1);return r;}
bool on(P A){return sub(mul(A.y,A.y),mul(mul(A.x,A.x),A.x))==16;}
P add(P A,P B){
 if(A==P{})return B;
 if(B==P{})return A;
 if(A.x==B.x && (A.y+B.y)%q==0)return {};
 Z h=(A==B)?mul(mul(3,mul(A.x,A.x)),inv(2*A.y%q)):mul(sub(A.y,B.y),inv(sub(A.x,B.x)));
 Z x=sub(sub(mul(h,h),A.x),B.x);
 return {x,sub(mul(h,sub(A.x,x)),A.y)};
}
P scale(P A,int n){P R{};for(int i=0;i<n;i++)R=add(R,A);return R;}
auto raytable(){
 const Ray gens[]={{1,-3},{4,3},{-5,-3},{-2,3},{1,-6},{-5,-9}};
 const int e[]={2,1,0,0,1,2};
 for(int i=0;i<6;i++){
  auto [a,b]=gens[i]; int l=a*a-a*b+b*b,t=0;
  for(int j=1;j<l;j++)if((a+b*j)%l==0)t=j;
  check((t*t+t+1)%l==0 && expm(f,2*(l-1)/3,l)==expm(t,e[i],l));
 }
 auto index=[](int a,int b){return (a/3)*F+b/3;};
 std::vector<int> phase(F*F,-1);phase[0]=0;
 std::vector<Ray> orbit={{1,0}};
 for(size_t n=0;n<orbit.size();n++){
  auto [a,b]=orbit[n];
  for(int i=0;i<6;i++){
   auto [r,s]=gens[i];int x=(a*r-b*s+50*f)%f,y=(a*s+b*r-b*s+50*f)%f;
   check(x%3==1 && y%3==0);
   int k=index(x,y),value=(phase[index(a,b)]+e[i])%3;
   if(phase[k]==-1){phase[k]=value;orbit.emplace_back(x,y);}
   check(phase[k]==value);
  }
 }
 check(orbit.size()==933120);
 for(int a=1;a<f;a+=3)for(int b=0;b<f;b+=3)
   check((phase[index(a,b)]!=-1)==(std::gcd(a*a-a*b+b*b,f)==1));
 return phase;
}
int main(){
 auto phase=raytable();
 for(int id=2;id<=3;id++){
  q=id==2 ? 5796998707501ULL : 6679634581621ULL;
  Z w=id==2 ? 3194261967530ULL : 4294045506467ULL;
  P A=id==2 ? P{1947177504792ULL,2551684620073ULL} : P{714656449993ULL,1889185479662ULL};
  P T=id==2 ? P{3906106452535ULL,3369906907218ULL} : P{89933564902ULL,4604216342247ULL};
  for(Z i=2;i*i<=q;i++)check(q%i!=0);
  check((q-1)%2197==0 && (mul(w,w)+w+1)%q==0);
  P B{mul(w,A.x),A.y};
  check(on(A)&&on(B)&&on(T)&&scale(T,13)==P{}&&scale(A,f)==P{}&&scale(B,f)==P{});
  check((scale(T,3)==P{mul(w,T.x),T.y}));
  for(int prime:{3,5,7,11}){
   P H=scale(A,f/prime),K=scale(B,f/prime);
   check(!(H==P{})&&!(K==P{}));
   for(int i=0;i<prime;i++)check(!(scale(H,i)==K));
  }
  std::array<Z,49> poly;
  for(auto &a:poly)check(bool(std::cin>>a));
  check(poly[48]==17);
  Z coeff[13];int cnt[13]={};
  for(auto &a:coeff)a=1;
  const int twists[3]={1,3,9};
  const P H=scale(A,3),K=scale(B,3);
  P row=A;
  for(int b=0;b<F;b++,row=add(row,K)){
   P Z0=row;
   for(int a=0;a<F;a++,Z0=add(Z0,H)){
    int label=phase[a*F+b];
    if(label<0)continue;
    P R=Z0;
    for(int v=1;v<=12;v++){
     R=add(R,T);
     int j=twists[label]*v%13;
     Z x=mul(mul(R.x,R.x),R.x);
     Z val=poly[48];
     for(int i=47;i>=0;i--){val=mul(val,x)+poly[i]; if(val>=q)val-=q;}
     check(val!=0);
     coeff[j]=mul(coeff[j],val);cnt[j]++;
    }
   }
  }
  Z proj=1;
  for(int t=1;t<=12;t++){
   check(cnt[t]==933120);
   int h=1;
   while((t*h)%13!=1)h++;
   for(int j=0;j<2;j++)h=expm(h,13,2197);
   check(expm(h,12,2197)==1 && (h*t)%13==1);
   proj=mul(proj,expm(coeff[t],h,q));
   std::cout<<"label "<<t<<"  count "<<cnt[t]<<"  product "<<coeff[t]<<"  weight "<<h<<'\n';
  }
  std::cout<<"index "<<id<<"  prime "<<q<<"  projection "<<proj<<"  residues";
  for(int m:{13,169,2197})std::cout<<" "<<expm(proj,(q-1)/m,q);
  std::cout<<std::endl;
 }
}
