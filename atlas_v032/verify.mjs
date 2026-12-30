// Run with Node.js 18 or newer. No network access, package downloads or file writes.
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {fileURLToPath} from "node:url";
import {dirname, join} from "node:path";
const root=dirname(fileURLToPath(import.meta.url));
const load=n=>readFileSync(join(root,n),'utf8');
const sha=b=>createHash('sha256').update(b).digest('hex');
for(const line of load('SHA256SUMS').trim().split(/\r?\n/)){
  const [h,n]=line.split('  ');
  if(!/^[a-f0-9]{64}$/.test(h)||!n||n.includes('..')||!/^[a-zA-Z0-9_./-]+$/.test(n)||sha(readFileSync(join(root,n)))!==h)throw Error('Checksum mismatch '+n);
}
// Exact integer and rational checks of the released points, index changes,
// Gram data, native output binding and finite witnesses. No rank engine runs here.
const ADDITIONS=JSON.parse(load('proof/v031_six.json'));
const certs=load("tables/six_certificates.jsonl").trim().split('\n').map(x=>JSON.parse(x.replace(/([:[,])(-?\d{16,})(?=[,\]])/g,'$1"$2"')));
const chk=(ok,m)=>{if(!ok)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function gcd(a,b){while(b){let c=a%b;a=b;b=c}return a<0n?-a:a}
function frac(a,b=1n){if(b<0n)return frac(-a,-b);if(!b)throw Error('denominator');let g=gcd(a,b);return [a/g,b/g]}
function rat(a){if(Array.isArray(a))return a;let s=String(a);if(s.includes('.'))return frac(BigInt(s.replace('.','')),10n**BigInt(s.split('.')[1].length));return frac(...s.split('/').map(BigInt))}
function add(a,b){let [x,X]=rat(a),[y,Y]=rat(b);return frac(x*Y+y*X,X*Y)}
function minus(a,b){let [n,d]=rat(b);return add(a,[-n,d])}
function mult(a,b){let [x,X]=rat(a),[y,Y]=rat(b);return frac(x*y,X*Y)}
function div(a,b){let [x,y]=rat(b);return mult(a,[y,x])}
const cmp=(a,b)=>minus(a,b)[0],sum=(...a)=>a.reduce(add,0),str=([n,d])=>n+(d===1n?'':'/'+d);
function on(A,P){
 let [x,X=1n]=String(P[0]).split('/').map(BigInt),[y,Y=1n]=String(P[1]).split('/').map(BigInt),[a,b,c,d,e]=A.map(BigInt);
 return X>0n&&Y>0n&&(y*y*X+a*x*y*Y+c*y*X*Y)*X*X===(x*x*x+b*x*x*X+d*x*X*X+e*X*X*X)*Y*Y
}
function cubic(A){let [a,b,c,d,e]=A.map(BigInt),p=a*a+4n*b,q=a*c+2n*d,r=c*c+4n*e,t=a*a*e+4n*b*e-a*c*d+b*c*c-d*d;let delta=-p*p*t-8n*q*q*q-27n*r*r+9n*p*q*r;return [p,8n*q,16n*r,delta]}
function inv(A,P){return P?[P[0],str(minus(0,sum(P[1],mult(A[0],P[0]),A[2])))]:null}
function plus(A,P,Q){
 if(!P||!Q)return P||Q;let [a,b,c,d,e]=A,[x,y]=P,[u,v]=Q,L;
 if(!cmp(x,u)){if(!cmp(sum(y,v,mult(a,x),c),0))return null;L=div(sum(mult(3,mult(x,x)),mult(2*b,x),d,mult(-a,y)),sum(mult(2,y),mult(a,x),c))}
 else L=div(minus(v,y),minus(u,x));
 let X=minus(sum(mult(L,L),mult(a,L)),sum(b,x,u)),Y=minus(mult(L,minus(x,X)),sum(y,mult(a,X),c));
 return [str(X),str(Y)]
}
function mod2(A,pts,cert){
 let [b,c,d,D]=cubic(A),maskList=[];const g=p=>[b,c,d].map(n=>Number(n%BigInt(p))),mod=(a,p)=>(a%p+p)%p;
 let f=(x,p)=>{let [l,m,n]=g(p);return mod(x**3+l*x*x+m*x+n,p)};
 let op=cert.odd_order_prime;chk(D%BigInt(op)!==0n&&Array.from({length:op},(_,x)=>f(x,op)).every(y=>y!==0),'root free');
 for(let [p,t,mask] of cert.characters){
  let [l,m]=g(p),df=mod(3*t*t+2*l*t+m,p);
  chk(D%BigInt(p)!==0n&&f(t,p)===0&&df!==0,'simple root');
  let sq=new Set(Array.from({length:p},(_,x)=>x*x%p)),value=0;
  for(let [i,[x]] of pts.entries()){let [n,q]=rat(x);let h=mod(Number((4n*n-BigInt(t)*q)*q%BigInt(p)),p);
   if(q%BigInt(p)!==0n&&!sq.has(h===0?df:h))value|=1<<i}
  chk(value===mask,'mask');maskList.push(value)
 }
 for(let v=1;v<(1<<pts.length);v++)chk(maskList.some(m=>((v&m).toString(2).split('1').length-1)%2),'binary rank');
}
function det(A){let a=A.map(r=>r.slice()),prev=1n;for(let i=0;i<a.length-1;i++){chk(a[i][i]>0n,'pivot');for(let j=i+1;j<a.length;j++)for(let k=i+1;k<a.length;k++)a[j][k]=(a[i][i]*a[j][k]-a[i][k]*a[j][i])/prev;prev=a[i][i]}return a.at(-1).at(-1)}
function checkSix(){
 let raw=JSON.parse(load('native/cases.json')),basis=JSON.parse(load('tables/six_bases.json')),ctrl=JSON.parse(load('control/outside_control.json')),cs=certs,runs=load('native/run.txt').trim().split('\n'),all=basis.concat([ctrl]);
 chk(sha(JSON.stringify(all))===runs[0]&&runs[9]==='PASS'&&load('native/status')==='0\n'&&load('native/run.err')==='','native');
 let steps=0,tests=0;
 for(let [i,[id,N,A,P]] of all.entries()){
 let row=runs[i+2].split(' '),n=P.length;
 chk(P.every(p=>on(A,p))&&eq(row.slice(0,-1).map(Number),[N,n,n,1,n,n,n,n]),'native '+id);
 if(i===6)continue;
 let c=cs[i],r=load("tables/six_additions.csv").trim().split('\n')[i+1].split(','),O=raw[i][3].slice();
 chk(id===c.id&&c.N===N&&eq(raw[i].slice(0,3),[id,N,A])&&eq(c.old_first_point,O[0])&&r[0]===id,'bind '+id);
 chk(c.final_index===1&&c.torsion_order===1&&c.r===7&&c.algebraic_rank===7&&c.rank_lower===7&&c.mwrank_upper===7&&c.GP_upper===7&&c.original_index===3**c.tripling_steps.length&&c.divisor===c.original_index**2,'rank '+id);
 for(let [q,v] of c.tripling_steps){
 let point=q.map(String),rhs=null;chk(on(A,point)&&v[0]===1,'membership');
 for(let [j,t] of v.entries())if(t)rhs=plus(A,rhs,t===1?O[j]:inv(A,O[j]));
 chk(eq(plus(A,point,plus(A,point,point)),rhs),'triple '+id);O[0]=point;steps++
 }
 chk(eq(O,P),'final basis '+id);mod2(A,P,c);
 let G=Array.from({length:n},(_,x)=>Array.from({length:n},(_,y)=>{let u=Math.max(x,y),p=c.entries[u*(u+1)/2+Math.min(x,y)];return BigInt(p[0])+BigInt(p[1])}));
 let D=[det(G),(2n*BigInt(c.scale))**BigInt(n)],native=[BigInt(row.at(-1)),10n**20n],old=ADDITIONS[i];
 for(let val of [D,native,...c.regulator_exact_bounds])chk(cmp(val,r[3])>=0n&&cmp(val,r[4])<=0n,'D '+id);
 chk(cmp(mult(r[3],c.divisor),old[6][0])>=0n&&cmp(mult(r[4],c.divisor),old[6][1])<=0n,'index ratio');
 for(let p=3;p<=c.residual_index_bound;p+=2){let prime=true;for(let j=2;j*j<=p;j++)if(p%j===0)prime=false;if(prime){chk(c.odd_primes_checked.includes(p),'prime '+p);tests++}}
 }
 return {triples:steps,primeListCoverage:tests,models:basis.length,control:ctrl[1],nativeDigest:runs[0]}}
function verifyOdd(){
 const mod=(n,p)=>((n%p)+p)%p,prime=n=>{for(let i=2;i*i<=n;i++)if(n%i===0)return false;return n>=2},inv=(n,p)=>{let u=mod(n,p),v=p,x=1,y=0;while(v){let t=Math.floor(u/v);[x,y]=[y,x-t*y];[u,v]=[v,u-t*v]}chk(u===1,'den');return mod(x,p)};
 const W=JSON.parse(load('proof/odd/witnesses.json')),E=JSON.parse(load('proof/odd/enlargements.json')),B=JSON.parse(load('tables/six_bases.json')).concat([JSON.parse(load('control/outside_control.json'))]),primes=Array.from({length:249},(_,j)=>j+3).filter(prime);
 let rows=0,mat=0,rej=0,counts=0,byModel=[];
 for(let [i,[id,N,A,pts]] of B.entries()){
 let w=W.models[i];chk(w.id===id,'id');
 let [a,b,c,d,e]=A,D=cubic(A)[3],cache=new Map();
 function card(q){if(cache.has(q))return cache.get(q);
  chk(q>3&&q<31000&&prime(q)&&D%BigInt(q)!==0n,'prime');
  let sq=new Uint8Array(q),h=1;for(let k=0;k<q;k++)sq[k*k%q]++;
  for(let x=0;x<q;x++)h+=sq[mod((a*x+c)**2+4*(((x+b)*x+d)*x+e),q)];cache.set(q,h);counts++;return h}
 let torsionGcd=0n;for(let [q,h] of w.torsion_witnesses){chk(card(q)===h,'tor');torsionGcd=gcd(torsionGcd,BigInt(q)*BigInt(h))}chk(torsionGcd===1n,'torsion unresolved');
 function point(q,pt){return pt.map(t=>{let [x,y=1]=t.split('/').map(Number);return mod(x*inv(y,q),q)})}
 function plus(P,Q,q){if(!P||!Q)return P||Q;
  let [x,y]=P,[z,t]=Q,L;
  if(x===z){let den=mod(y+t+a*x+c,q);if(den===0)return null;L=mod((3*x*x+2*b*x+d-a*y)*inv(den,q),q)}
  else L=mod((t-y)*inv(z-x,q),q);
  let X=mod(L*L+a*L-b-x-z,q);return [X,mod(L*(x-X)-y-a*X-c,q)]}
 function times(k,P,q){let x=null;while(k){if(k&1)x=plus(x,P,q);P=plus(P,P,q);k>>=1}return x}
 function row(p,[q,h,j,v]){chk(q!==p&&card(q)===h&&h%p===0&&h%(p*p)!==0,'cardinality');chk(v.length===pts.length&&v[j]===1&&v.every(u=>Number.isInteger(u)&&u>=0&&u<p),'shape');
  let img=pts.map(P=>times(h/p,point(q,P),q)),T=img[j];chk(T&&times(p,T,q)===null,'anchor');chk(v.every((k,n)=>eq(times(k,T,q),img[n])),'mismatch');return v}
 function full(m,p){let a=m.map(r=>r.slice());for(let j=0;j<a.length;j++){let k=a.findIndex((r,h)=>h>=j&&r[j]!==0);chk(k>=0,'rank');[a[k],a[j]]=[a[j],a[k]];for(let u=j+1;u<a.length;u++){let x=a[u][j],y=a[j][j];for(let v=j;v<a.length;v++)a[u][v]=mod(a[u][v]*y-x*a[j][v],p)}}}
 let cert=(E[id]||w).tests;chk(Object.keys(cert).length===primes.length,'primes');let start=rows;
 for(let p of primes){let R=cert[p];chk(R.length===pts.length,'missing');let m=R.map(t=>row(p,t));full(m,p);mat++;rows+=m.length}
 let [q,h,j,v]=cert[5][0],bad=v.slice();bad[(j+1)%v.length]=(bad[(j+1)%v.length]+1)%5;
 for(let fn of [()=>row(5,[q,h,j,bad]),()=>row(5,[q,h+1,j,v]),()=>full([...cert[5].slice(0,-1).map(t=>t[3]),v],5)]){let thrown=false;try{fn()}catch(err){thrown=true}chk(thrown,'accepted negative');rej++}
 byModel.push([N,rows-start])
 }
 return {rows,mat,rej,counts,byModel}
}
function allModels(){
 let p=load("tables/points_23711.jsonl").trim().split('\n'),g=load("tables/Gram_23711.csv").trim().split('\n').slice(1),mk=JSON.parse(load('Atlas_V032.html').split('id="payload">')[1].split('</script>')[0]),b=JSON.parse(load("tables/six_bases.json")),old=JSON.parse(load("MW_Atlas_V032_Gram_900B.html").split('id="dataset">')[1].split('</script>')[0]);
 let ids=new Set(),coef=new Set(),npoints=0,cat={below:0,split:0,above:0},dims={},control=JSON.parse(load("control/outside_control.json"));
 chk(p.length===g.length&&g.length===23711&&mk.atlas.length===g.length,'count');
 for(let [j,s] of p.entries()){
 let rec=JSON.parse(s),[id,N,A,Q]=rec,c=g[j].split(','),r=mk.atlas[j],pri=old[j],D=cubic(A)[3];
 chk(N>0&&N<9e11&&N!==control[1]&&D&&D%BigInt(N)===0n,'disc '+j);
 chk(!ids.has(id)&&!coef.has(A.join())&&Q.every(P=>on(A,P)),'point '+id);ids.add(id);coef.add(A.join());npoints+=Q.length;dims[Q.length]=(dims[Q.length]||0)+1;
 chk(c[0]===id&&+c[1]===N&&+c[2]===Q.length&&eq(rec,r.slice(0,4)),'key '+j);
 let arr=[];for(let z=0;z<8;z+=2){let l=r[4][z],t=r[4][z+1];arr.push(l,l.slice(0,l.length-t.length)+t)}
 chk(eq(arr,c.slice(3,11))&&c[14]===['below','split','above'][r[5]],'scalar '+j);cat[c[14]]++;
 if(j<23705)chk(eq([id,N,Q.length,c[14],A,Q,arr],pri.slice(0,7)),'old '+id);
 else chk(eq(rec,b[j-23705])&&eq(pri[5],Q)&&eq(pri[8],certs[j-23705].entries)&&eq(pri[6],arr)&&pri[7]===certs[j-23705].scale&&eq(pri[4],A)&&eq(Q.slice(1),pri[5].slice(1))&&id===pri[0]&&N===pri[1],'six '+id)
 }
 chk(eq(mk.outside.slice(0,4),control)&&control[3].every(P=>on(control[2],P)),'control');
 return {npoints,ids:ids.size,coef:coef.size,dims,cat,control:control[1]}}
const metadata=JSON.parse(load("metadata.json"));
for (const [n,h] of Object.entries(metadata.sha256))chk(sha(load(n))===h,'table '+n);
for (const [n,v] of Object.entries(metadata.unchanged_prefixes))chk(sha(load(n).slice(0,v.bytes))===v.sha256,'prefix '+n);
chk(sha(load('proof/cases.json'))===JSON.parse(load('proof/odd/witnesses.json')).cases_sha256,'cases');
chk(load('proof/cases.json')===load('native/cases.json')&&load('proof/six_bases.json')===load('tables/six_bases.json'),'proof binding');
const result={atlas:allModels(),bases:checkSix(),witnesses:verifyOdd()};
console.log(JSON.stringify(result,null,2));
