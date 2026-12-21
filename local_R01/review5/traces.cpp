// Independent check of all split-prime point counts in theta5.py.
// C++17. Coefficients and finite differences for y^2 = x^3 + 13860^2.
#include <iostream>
#include <vector>
#include <cstdint>
int main(){
    constexpr int n=240000; 
    std::vector<bool> isprime(n+1,true);
    for(int i=2;i*i<=n;i++) if (isprime[i]) for(int j=i*i;j<=n;j+=i) isprime[j]=false;
    std::vector<int8_t> chi(n);
    for(int q=2;q<=n;q++) if(isprime[q] && q%3==1 && q!=7){
        chi[0]=0;
        for(int j=1;j<q;j++) chi[j]=-1;
        for(int64_t j=1;j<=q/2;j++) chi[(j*j)%q]=1;
        int r=(13860*13860)%q, d=1,s=6,trace=0;
        for (int j=0;j<q;j++){
            trace-=chi[r];
            r+=d; if(r>=q)r-=q;
            d+=s; if(d>=q)d-=q;
            s+=6; if(s>=q)s-=q;
        }
        if (r!=(13860*13860)%q || d!=1 || s!=6 || trace*trace>4*q) return 1;
        std::cout<<q<<" "<<trace<<"\n";
    }
}
