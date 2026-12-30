"""Portable Atlas viewer. Python 3.11+. Usage: python3 -B build_viewer.py ATLAS_DIR NEW.html"""
import csv, hashlib, io, json, re, sys
from pathlib import Path

HTML = r'''<!doctype html>
<html lang="mk"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>Мордел–Вајл · Атлас V0.3.2</title>
<style>
:root{--ink:#122d3b;--paper:#f4f5f0;--muted:#536976;--green:#096c61;--line:#d6e0de;--mint:#dff3e9;--warm:#ffe6ad;--deep:#102e3e}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.46 system-ui, sans-serif;font-variant-numeric:tabular-nums}
header{background:var(--deep);color:#fff;border-bottom:4px solid #37998b}
.wrap{max-width:1450px;margin:auto;padding:22px clamp(14px,3vw,44px)}
.top,.spread,.switches,.pager{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.over{font-size:.77rem;letter-spacing:.13em;font-weight:700;text-transform:uppercase;color:var(--green)}
header .over{color:#97dfcc}
h1,h2,p,h3{margin:0}
h1{font:normal clamp(2rem,3.4vw,3.1rem)/1.18 Georgia,serif;margin:5px 0 7px}
h2{font-size:1.23rem;overflow-wrap:anywhere}h3{font-size:.95rem;margin-top:17px}header p{color:#c4d9df}
.mark{border:1px solid #78a4ad;padding:6px 12px;border-radius:30px;font-weight:600;font-size:.8rem}
.switches{display:grid;grid-template-columns:repeat(4,1fr);margin-bottom:18px}
input,select,button{font:inherit;color:inherit;background:#fff;border:1px solid #b5c8c9;border-radius:7px;padding:8px 11px;min-width:0}
button,select{cursor:pointer}button:hover:not(:disabled){border-color:var(--green);background:#f4faf7}
:focus-visible{outline:3px solid #e9a957;outline-offset:2px}
button:disabled{opacity:.42;cursor:default}
.switches button{display:flex;align-items:center;gap:13px;padding:13px;text-align:left;font-weight:600;line-height:1.2}
.switches button b{font-size:1.55rem;white-space:nowrap}
.switches button:last-child{border-style:dashed;background:#fff9ec}
.switches button[aria-pressed=true]{background:var(--green);color:white;border:1px solid var(--green)}
.switches button:last-child[aria-pressed=true]{background:#774b08;border-color:#774b08}
.box{background:white;border:1px solid var(--line);border-radius:12px;min-width:0}
.layout{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(390px,1fr);gap:16px;align-items:start}
.filters{display:grid;grid-template-columns:1.35fr .8fr 1fr auto;gap:9px;align-items:end;padding:16px 15px 9px}
label{color:var(--muted);font-weight:600;font-size:.8rem}
label>*{margin-top:4px;font-weight:400;font-size:.9rem;width:100%;height:40px}
.filters button{height:40px;font-size:.9rem}
.summary,.pager{padding:8px 15px 14px;font-size:.84rem;color:var(--muted)}
.summary b{color:var(--ink)}
.scroll{overflow:auto}table{border-collapse:collapse;width:100%;text-align:left;font-size:.86rem}th,td{border-bottom:1px solid var(--line);padding:9px}
th{color:var(--muted);background:#eef3f1;font-size:.76rem;white-space:nowrap}
td:first-child,th:first-child{padding-left:15px}
#models tr{cursor:pointer}#models tr:hover{background:#f6faf9}#models tr.on{background:var(--mint);box-shadow:inset 4px 0 var(--green)}
#models button{background:transparent;border:none;padding:0;color:var(--green);font-weight:650;text-align:left;white-space:nowrap}
.pager{padding-top:12px}.pager button{font-size:.88rem}
#detail{padding:18px 20px;scroll-margin-top:10px}
.tag{font-size:.77rem;color:var(--green);background:var(--mint);padding:4px 8px;border-radius:5px;font-weight:650;display:inline-block}
.note{padding:10px 12px;background:#fff7e3;border-left:3px solid #d39933;margin:12px 0;font-size:.88rem}
code,.num{font: .86rem/1.55 ui-monospace,monospace;overflow-wrap:anywhere}
.clause{margin-top:8px;color:var(--muted);font-size:.86rem}
.values{display:grid;grid-template-columns:auto 1fr;gap:6px 12px;margin:10px 0;font-size:.87rem}
.values b{font-weight:600}
.range{color:var(--green);background:#eef8f4;padding:10px 12px;margin:12px 0;border-radius:6px}
#detail td{padding:5px 10px}.export{font-size:.83rem;margin-top:14px}
footer{margin-top:18px;padding-top:14px;border-top:1px solid #c5d4d0;color:var(--muted);font-size:.83rem}
footer p{margin:4px 0}
@media(max-width:1050px){.layout{grid-template-columns:minmax(0,1fr) minmax(340px,.9fr)}.filters{grid-template-columns:1fr 1fr}.switches button{display:block}.switches b{display:block;margin-bottom:3px}}
@media(max-width:830px){.layout{grid-template-columns:1fr}.switches{grid-template-columns:1fr 1fr}#detail{padding:15px}.switches button{font-size:.89rem}.wrap{padding:15px}}
@media print{header{color:black;background:white}header p,header .over{color:var(--ink)}.switches,#list,.export{display:none}.layout{display:block}.box{border:0}#detail{padding:0}}
</style></head>
<body><header><div class="wrap"><div class="top"><span class="over">NOVA Q / EIT &nbsp; · &nbsp; V0.3.2</span><span class="mark">Офлајн · V0.3.2</span></div>
<h1>Атлас на Мордел–Вајл</h1><p>Избрани елиптични криви над ℚ &nbsp;·&nbsp; 0 &lt; N &lt; 900 000 000 000</p></div></header>
<main class="wrap">
<noscript>За да ги прикажете локалните податоци, овозможете JavaScript во прелистувачот.</noscript>
<nav class="switches" aria-label="Избор на група">
<button data-mode="all"><b>23 711</b>Сите модели</button>
<button data-mode="exact"><b>6</b>Точен ранг 7</button>
<button data-mode="changed"><b>4</b>Коригирани бази</button>
<button data-mode="outside"><b>1</b>Контрола со ранг 8<br>надвор од Атласот</button></nav>
<div class="layout"><section class="box" id="list" aria-label="Список на модели">
<div class="filters">
<label>Модел или кондуктор<input type="search" id="search" placeholder="Пр. 858426129202" autocomplete="off"></label>
<label>Број точки<select id="size"><option value="">Сите</option><option>3</option><option>4</option><option>5</option><option>6</option><option>7</option></select></label>
<label>Праг N¹⁄²⁰<select id="side"><option value="">Сите</option><option value="0">Под</option><option value="1">Меѓу V и H</option><option value="2">Над</option></select></label>
<button id="reset">Исчисти</button></div>
<div id="summary" class="summary" role="status"></div>
<div class="scroll"><table><thead><tr><th>Модел</th><th>N</th><th>Точки</th><th>Ранг</th><th>Праг</th></tr></thead><tbody id="models"></tbody></table></div>
<div class="pager"><button id="prev">← Назад</button><span id="page"></span><button id="next">Следна →</button></div>
</section><article class="box" id="detail" tabindex="-1" aria-label="Податоци за избраниот модел"></article></div>
<footer><p><b>Читање на податоците.</b> Кај првите 23 705 модели бројот на независни точки дава долна граница за рангот. D е детерминанта на Грамовата матрица за дадената подгрупа. За шесте проверени бази и одделната контрола D е и регулатор на целата група.</p>
<p>V е корен од D од степен еднаков на бројот на точки. H е најмалиот висински праг што дозволува толку независни точки. Под и над означуваат дека и V и H се на истата страна од N¹⁄²⁰. Изборот на кривите не е исцрпен.</p>
<p>Тони Младеновски и Михаил Младенски · NOVA Q / EIT · V0.3.2 · DOI 10.5281/zenodo.25778260 · Податоците се вградени во овој документ.</p></footer></main>
<script type="application/json" id="payload">__DATA__</script>
<script>
"use strict";
const by=id=>document.getElementById(id), db=JSON.parse(by("payload").textContent);
const labels=["Под","Меѓу V и H","Над"], codes=["below","split","above"], limit=14;
const catalogue=[...db.atlas.slice(-6),...db.atlas.slice(0,-6)];
let mode="all", hits=[], page=0, selected=null;
function count(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g," ")}
function decode(r){
  const [id,N,coefficients,points,pairs,cat]=r;
  const intervals={};
  ["D","V","H","cap"].forEach((key,j)=>{
    const lo=pairs[2*j], tail=pairs[2*j+1];
    intervals[key]=[lo,lo.slice(0,lo.length-tail.length)+tail];
  });
  return {version:"0.3.2",scope:r===db.outside?"control":"atlas",id,N,coefficients,points,
    rank_lower:points.length,classification:codes[cat],intervals,certificate:db.certs[id]||null};
}
function display(r){
  selected=r;
  if(!r){by('detail').innerHTML='<h2>Нема резултати</h2><p class="clause">Променете го пребарувањето или исчистете ги филтрите.</p>';return}
  const x=decode(r), c=x.certificate, outside=x.scope==="control";
  const range=k=>"["+x.intervals[k].join(", ")+"]";
  const note=c&&c.basis_changed?'<div class="note"><strong>Коригирана база · индекс '+c.original_index+' → 1</strong><br>Првата точка е сменета од ('+c.old_first_point.join(", ")+') во ('+x.points[0].join(", ")+'). Првичната детерминанта се дели со '+c.divisor+'.</div>':"";
  by('detail').innerHTML=
   '<div class="spread"><span class="over">'+(outside?'Контрола · надвор од Атласот':'Избран модел')+'</span><span class="tag">'+(c?'Точен ранг '+c.algebraic_rank:'Ранг ≥ '+x.rank_lower)+'</span></div>'+
   '<h2>'+x.id+'</h2><p class="clause">Кондуктор N = '+count(x.N)+'</p>'+
   (c?'<p class="clause">2-десцент · SageMath и PARI/GP &nbsp;['+c.rank_lower+', '+c.GP_upper+']<br>Индекс 1 · Ред на торзионата подгрупа 1</p>':'<p class="clause">Историски запис · точниот ранг не е проверен во оваа ревизија.</p>')+
   note+'<div class="range"><b>'+(c?'Регулатор на целата група':'Детерминанта на подгрупата')+'</b><div class="num">D ∈ '+range('D')+'</div></div>'+
   '<div class="values">'+['V','H','cap'].map(k=>'<b>'+(k==='cap'?'N¹⁄²⁰':k)+'</b><span class="num">'+range(k)+'</span>').join('')+'</div>'+
   '<p class="clause">'+['V &lt; H &lt; N¹⁄²⁰','V &lt; N¹⁄²⁰ &lt; H','N¹⁄²⁰ &lt; V &lt; H'][r[5]]+'</p>'+
   '<h3>Вајерштрасова равенка</h3><div>y² + a₁xy + a₃y = x³ + a₂x² + a₄x + a₆</div><code>[a₁, a₂, a₃, a₄, a₆] = ['+x.coefficients.join(', ')+']</code>'+
   '<h3>'+(c?'Подредена база':'Подредени точки')+'</h3><div class="scroll"><table><thead><tr><th>Точка</th><th>x</th><th>y</th></tr></thead><tbody>'+
   x.points.map(([a,b],j)=>'<tr><td>P'+(j+1)+'</td><td class="num">'+a+'</td><td class="num">'+b+'</td></tr>').join('')+
   '</tbody></table></div><button class="export" id="save">Преземи го записот · JSON ↓</button>';
  by('save').onclick=()=>{
    const a=document.createElement('a'), u=URL.createObjectURL(new Blob([JSON.stringify(x,null,2)],{type:"application/json"}));
    a.href=u;a.download='V032_'+x.scope+'_'+x.id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),2000);
  };
}
function draw(){
 const visible=hits.slice(page*limit,(page+1)*limit);
 by("models").innerHTML=visible.map((r,i)=>'<tr data-row="'+i+'" class="'+(r===selected?'on':'')+'"><td><button aria-pressed="'+(r===selected)+'">'+r[0]+'</button></td><td>'+r[1]+'</td><td>'+r[3].length+'</td><td>'+(db.certs[r[0]]?'':'≥ ')+r[3].length+'</td><td>'+labels[r[5]]+'</td></tr>').join("");
 by('prev').disabled=page===0;by('next').disabled=(page+1)*limit>=hits.length;
 by('page').textContent=hits.length?count(page*limit+1)+'–'+count(page*limit+visible.length)+' / '+count(hits.length):'0 / 0';
}
function refresh(){
 const term=by('search').value.toLowerCase().replace(/[\s,.]/g,''), s=by('size').value, cap=by('side').value;
 const ext=mode==='outside', groups=[0,0,0];
 hits=(ext?[db.outside]:catalogue).filter(r=>{
   const cert=db.certs[r[0]];
   if((mode==='exact'&&!cert)||(mode==='changed'&&!(cert&&cert.basis_changed)))return false;
   if((s&&r[3].length!==Number(s))||(cap!==''&&r[5]!==Number(cap)))return false;
   if(term&&!r[0].toLowerCase().includes(term)&&!String(r[1]).includes(term))return false;
   groups[r[5]]++;return true;
 });
 by('summary').innerHTML=ext?'<b>Одделна контрола</b> · Исклучена од вкупниот број':'<b>'+count(hits.length)+' модели</b> · Под '+count(groups[0])+' · Меѓу '+count(groups[1])+' · Над '+count(groups[2]);
 page=0;display(hits[0]);draw();
}
function choose(next){
 mode=next;
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));
 for(const id of ['search','size','side']){by(id).value='';by(id).disabled=mode==='outside'||(id==='size'&&mode!=='all')}
 refresh();
}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>choose(b.dataset.mode));
by('search').oninput=refresh;by('size').onchange=by('side').onchange=refresh;
by('reset').onclick=()=>choose("all");
by('models').onclick=e=>{
 const el=e.target.closest('tr[data-row]');if(!el)return;
 display(hits[page*limit+Number(el.dataset.row)]);draw();
 if(window.innerWidth<=830)by('detail').focus();
 else by('models').querySelector('tr.on button').focus({preventScroll:true});
};
for(const [k,step] of [['prev',-1],['next',1]])by(k).onclick=()=>{
 page+=step;display(hits[page*limit]);draw();by('list').scrollIntoView({block:'start'});
};
choose(mode);
</script></body></html>
'''


def build(root):
    meta = json.loads((root/'metadata.json').read_bytes())
    if meta['version'] != '0.3.2' or meta['control_in_atlas']:
        raise ValueError('wrong version or scope')
    def read(p):
        b = (root/p).read_bytes()
        if hashlib.sha256(b).hexdigest() != meta['sha256'][p]:
            raise ValueError(p)
        return b.decode()
    def rows(p):
        return list(csv.DictReader(io.StringIO(read(p))))
    def encode(rec, row):
        key, N, a, pts = rec
        if [key, N, len(pts)] != [row['id'], int(row['N_reported']), int(row['s'])]:
            raise ValueError('bad join')
        if not re.fullmatch('[a-zA-Z0-9_-]+', key) or not all(re.fullmatch(r'-?\d+(/\d+)?',v) for p in pts for v in p):
            raise ValueError(key)
        if max(map(abs,a+[N])) >= 2**53:
            raise ValueError('unsafe JS integer')
        intervals = []
        for label in ['D','V','H','cap']:
            lo, hi = row[label+'_lo'],row[label+'_hi']
            if len(lo)!=len(hi) or not all(re.fullmatch(r'\d+\.\d+',v) for v in (lo,hi)):
                raise ValueError('decimal width')
            i=next((i for i,(x,y) in enumerate(zip(lo,hi)) if x!=y),len(hi))
            intervals.extend([lo,hi[i:]])
            if lo[:i]+intervals[-1] != hi:
                raise ValueError('endpoint')
        return rec+[intervals,['below','split','above'].index(row['classification'])]
    points = map(json.loads, read('tables/points_23711.jsonl').splitlines())
    atlas = [encode(r,g) for r,g in zip(points,rows('tables/Gram_23711.csv'),strict=True)]
    c = json.loads(read('control/outside_rank8.json'))
    outside = encode(c['input'],rows('control/outside_rank8.csv')[0])
    certs = list(map(json.loads,read('tables/six_certificates.jsonl').splitlines()))+[c['certificate']]
    # Keep all large integer certificates in the source, avoiding loss of precision in JavaScript.
    keys = 'algebraic_rank rank_lower mwrank_upper GP_upper original_index final_index basis_changed divisor old_first_point torsion_order regulator_lower regulator_upper'.split()
    compact = {c['id']:{k:c[k] for k in keys} for c in certs}
    if len(atlas)!=23711 or len(compact)!=7 or sum(c['basis_changed'] for c in certs)!=4:
        raise ValueError('counts')
    for rec in atlas[-6:]+[outside]:
        if compact[rec[0]]['regulator_lower'] != rec[4][0]:
            raise ValueError('regulator')
    payload=json.dumps(dict(atlas=atlas,outside=outside,certs=compact),separators=(',',':'))
    return HTML.replace('__DATA__',payload.replace('<',r'\u003c')).encode()


if __name__=='__main__':
    data=build(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('xb') as out:
        out.write(data)
    print(len(data),hashlib.sha256(data).hexdigest())
