// Ray-class product on the fixed auxiliary CM model Y^2 = X^3 + 16.
// Input rows are public field witnesses supplied and verified by project.py.
#include <cstdint>
#include <iostream>
#include <vector>
#include <array>
#include <omp.h>
#include <stdexcept>
using U=uint64_t;
using W=__uint128_t;
using namespace std;
const int f=3465;
U q;
void need(bool x){if(!x)throw runtime_error("inconsistent finite datum");}
inline U mul(U a,U b){return W(a)*b%q;}
inline U sub(U a,U b){return a>=b?a-b:q+a-b;}
U power(U x,U n){U r=1;while(n){if(n%2)r=mul(r,x);x=mul(x,x);n/=2;}return r;}
struct Point{U x=0,y=0;bool O=true;};
Point plusP(Point A,Point B){
 if(A.O)return B;
 if(B.O)return A;
 if(A.x==B.x && (A.y!=B.y || !A.y))return Point{};
 U s=A.x==B.x?mul(3*mul(A.x,A.x)%q,power(2*A.y%q,q-2)):mul(sub(A.y,B.y),power(sub(A.x,B.x),q-2));
 U z=sub(sub(mul(s,s),A.x),B.x);
 return {z,sub(mul(s,sub(A.x,z)),A.y),false};
}
int main(){
 U w,x,y,ux,uy;int p,s,k;
 cin>>p>>q>>w>>x>>y>>ux>>uy>>s>>k;
 need(bool(cin) && q<(U(1)<<50) && (p==11||p==13||p==17||p==19) && (s==0||s==3||s==7));
 need(k==29||k==49);
 vector<U> poly(k);
 for(auto &v:poly){cin>>v;need(v<q);}
 // Cubic-residue exponents at 5, split 7 and 11, -1 at nonunits.
 int d[12][12][12]{};
 for(int r:{5,7,11})for(int i=0;i<r;i++)for(int j=0;j<r;j++)cin>>d[r][i][j];
 need(bool(cin));
 array<Point,f>A{},B{};
 for(int a=1;a<f;a++){
  A[a]=plusP(A[a-1],{x,y,false});
  need(!A[a].O);
  B[a]={mul(w,A[a].x),A[a].y,false};
 }
 array<U,289> prod{};prod.fill(1);
 array<int,289> count{};
 int labels=(p%3==2?p*p:p)-1;
 int limit=p==11?1:labels;
 vector<Point>C(limit+1);
 for(int v=1;v<=limit;v++){
  if(p==11)continue;
  Point R;
  for(int j=0;j<v%p;j++)R=plusP(R,{ux,uy,false});
  for(int j=0;j<v/p;j++)R=plusP(R,{mul(w,ux),uy,false});
  C[v]=R;
 }
 // Each worker uses its own products. Modular multiplication is exact.
 #pragma omp parallel num_threads(5)
 {
  array<U,289> part{};part.fill(1);
  array<int,289> numbers{};
  #pragma omp for schedule(static)
  for(int block=0;block<limit*(f/3);block++){
   int b=3*(block%(f/3)),v=1+block/(f/3);
   Point J=plusP(B[b],C[v]);
   int n=0,keys[f/3],ids[f/3];
   U prefix[f/3+1],den[f/3];
   prefix[0]=1;
   for(int a=1;a<f;a+=3){
    int i=d[5][a%5][b%5],j=d[7][a%7][b%7],l=d[11][a%11][b%11];
    if(i<0||j<0||l<0)continue;
    int e=(b/3-i-j-l+24)%3;
    int key;
    if(p%3==2){
     int g=(p==11?a%p:v%p),h=(p==11?b%p:v/p);
     for(int u=0;u<e;u++){int tmp=g;g=(p-h)%p;h=(tmp-h+p)%p;}
     key=g+p*h;
    } else key=v*(e==0?1:(e==1?s:s*s))%p;
    ids[n]=a;keys[n]=key;
    // Distinct abscissas follow from the independent module basis.
    den[n]=J.O?1:sub(A[a].x,J.x);
    need(den[n] && key>0 && key<=labels);
    prefix[n+1]=mul(prefix[n],den[n]);
    n++;
   }
   U inv=power(prefix[n],q-2);
   for(int i=n-1;i>=0;i--){
    int a=ids[i],key=keys[i];
    U X=A[a].x;
    if(!J.O){
     U slope=mul(sub(A[a].y,J.y),mul(inv,prefix[i]));
     X=sub(sub(mul(slope,slope),X),J.x);
    }
    inv=mul(inv,den[i]);
    U X3=mul(mul(X,X),X),value=0;
    for(auto c:poly){value=mul(value,X3)+c;if(value>=q)value-=q;}
    need(value!=0);
    part[key]=mul(part[key],value);numbers[key]++;
   }
   need(inv==1);
  }
  #pragma omp critical
  for(int j=1;j<=labels;j++){prod[j]=mul(prod[j],part[j]);count[j]+=numbers[j];}
 }
 for(int j=1;j<=labels;j++){
  need(count[j]==(p==11?7776:933120));
  cout<<j<<" "<<count[j]<<" "<<prod[j]<<"\n";
 }
}
