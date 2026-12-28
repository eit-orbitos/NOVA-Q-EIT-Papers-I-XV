"""Regenerate the A3 R02-A1 data poster from the stored demo and the exact paper PDF."""
import math, json, hashlib, sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A3
from reportlab.lib.colors import HexColor, Color
from fontTools.ttLib import TTFont as OpenFont
from fontTools.pens.basePen import BasePen
from hspace_v04 import demo,example,canon,SYMBOLS
from audit_gate_r02 import VerifiedSpace
import cv2, numpy as np, fitz
from reportlab.lib.utils import ImageReader
from PIL import Image
root=Path(__file__).resolve().parents[1]
paper,out=map(Path,sys.argv[1:3])
doc=fitz.open(paper)
assert 'R02-A1' in doc[0].get_text() and 'mmladenski077@gmail.com' in doc[0].get_text()
digest=hashlib.sha256(paper.read_bytes()).hexdigest()
payload='https://doi.org/10.5281/zenodo.25700889'
assert payload in [k.get('uri') for k in doc[0].get_links()]
d=demo()
verified=VerifiedSpace(canon(d['space']),d['space_trust'],d['archive_trust'])
frames={(e['t'],e['r']):e['packet'] for e in d['space']['frames']}
attempts=[a['body'] for a in example()['attempts']]
ref=json.loads((root/'logs/reference_summary.json').read_text())
numbers=json.loads((root/'logs/numeric_r02.json').read_text())
baseline=json.loads((root/'logs/results.json').read_text())
gate=json.loads((root/'logs/gate_r02.json').read_text())
n=sum(len(p['voxels']) for p in frames.values())
assert n==gate['verified_voxels']==4224 and d['space_trust']==baseline['hspace']['space_root']
assert [r['accepted'] for r in attempts]==[True,False,True,True]
assert len(frames)==10 and ref['records']==106 and len(numbers['bsd'])==46 and numbers['minor_count']==251
assert len(gate['cases'])==30 and len(numbers['corruptions_rejected'])==5
assert sum(len((root/'logs'/f).read_text().splitlines()) for f in ('lean.log','lean_r02.log'))==25
W,H=A3
C=canvas.Canvas(str(out),pagesize=A3,invariant=True,pageCompression=1)
C.setTitle('Holographic Evidence Memory for the Millennium Problems | Paper XXXI R02-A1')
C.setAuthor('Toni Mladenovski and Mihail Mladenski')
C.setSubject('NOVA Q / EIT Networks LLC. 5D H-Space synthetic archive. Preprint R02-A1. SHA-256 '+digest)
fonts=Path('/usr/share/fonts/truetype')
for name,rel in [('R','artifacts/inter/Inter_400Regular.ttf'),('B','artifacts/inter/Inter_700Bold.ttf'),('G','artifacts/space-grotesk/SpaceGrotesk_700Bold.ttf'),('M','dejavu/DejaVuSansMono.ttf')]:
 pdfmetrics.registerFont(TTFont(name,str(fonts/rel)))
zh=OpenFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',fontNumber=2)
glyphs=zh.getGlyphSet()
class Outlines(BasePen):
 def _moveTo(self,p):path.moveTo(*p)
 def _lineTo(self,p):path.lineTo(*p)
 def _curveToOne(self,a,b,c):path.curveTo(*a,*b,*c)
 def _closePath(self):path.close()
def glyph(x,y,char,size,col):
 global path
 glyph=glyphs[zh.getBestCmap()[ord(char)]]
 path=C.beginPath()
 glyph.draw(Outlines(glyphs))
 C.saveState()
 s=size/zh['head'].unitsPerEm
 C.translate(x-size/2,H-y-size*.38)
 C.scale(s,s)
 C.setFillColor(HexColor(col));C.drawPath(path,fill=1,stroke=0);C.restoreState()
bg='#050E1D'; ink='#F2F8FF'; sm='#B1C7DC'; dim='#88A5C1'; rule='#27455E'
teal='#56F6D7'; sun='#FFD38D'; blue='#67C4FF'; lilac='#C19CFF'
def color(c,a=1):
 c=HexColor(c);return Color(c.red,c.green,c.blue,alpha=a)
def line(x,y,X,Y,c=rule,w=.6,a=1):
 C.setStrokeColor(color(c,a));C.setLineWidth(w);C.line(x,H-y,X,H-Y)
def dot(x,y,r,c,a=1):
 C.setFillColor(color(c,a));C.circle(x,H-y,r,fill=1,stroke=0)
def text(x,y,s,sz,c=ink,f='R',align='left',url=None):
 w=pdfmetrics.stringWidth(s,f,sz)
 xx=x-{'left':0,'mid':.5,'right':1}[align]*w
 assert 0<xx and xx+w<W,(s,xx,w)
 C.setFont(f,sz);C.setFillColor(color(c));C.drawString(xx,H-y,s)
 if url:C.linkURL(url,(xx,H-y-3,xx+w,H-y+sz*.9),relative=0,thickness=0)
def halo(x,y,w,h,c,alpha):
 C.saveState();C.translate(x,H-y);C.scale(w,h)
 for k in range(32,0,-1):
  r=k/32
  C.setFillColor(color(c,alpha*(1-r)**1.4/12));C.circle(0,0,r,stroke=0,fill=1)
 C.restoreState()
C.setFillColor(HexColor(bg));C.rect(0,0,W,H,fill=1,stroke=0)
halo(574,408,600,460,'#06459C',.48)
halo(185,681,580,355,'#0A6579',.29)
L,R=42,W-42
# Vector publisher mark
C.setLineCap(1)
for i in range(3):
 C.saveState();C.translate(56,H-41);C.rotate(30+i*60);C.setStrokeColor(color(teal,.85))
 C.setLineWidth(.94); C.ellipse(-15,-6,15,6,fill=0,stroke=1);C.restoreState()
dot(56,41,2,ink)
text(80,46,'NOVA Q',16,ink,'G')
text(159,45,'/   EIT NETWORKS LLC',11,teal,'B')
text(R,45,'PAPER XXXI   /   R02-A1     •     27 DEC 2026',11.3,sm,'M','right')
line(L,66,R,66)
text(L,114,'Holographic Evidence Memory',46,ink,'G')
text(L,153,'for the Millennium Problems',33,teal,'G')
text(L,184,'Toni Mladenovski',14,ink,'B')
text(226,184,'Mihail Mladenski',14,ink,'B')
for x,mail in [(L,'info@eitnetworks.org'),(226,'mmladenski077@gmail.com')]:
 text(x,202,mail,10.6,sm,'R',url='mailto:'+mail)
text(R,183,'PREPRINT  /  R02-A1',11,sun,'B','right')
text(R,202,'Project origin  /  18 April 2026',10.4,sm,'R','right')
line(L,224,R,224)
text(L,259,'5D H-Space',23,ink,'G')
text(202,258,'4 attempts    /    10 frames    /    4,224 byte voxels',12.2,sm,'M')
text(L,283,'Each byte has an address (x, y, z), an attempt number t and a relation r.',13,sm)
columns=[223,386,549,712]
levels=[700,559,419]
colors=[blue,teal,lilac]
for j in range(12):
 y=353+j*36
 line(150,y,R,y,'#6387B5',.28,.18)
for x in columns:
 for i in range(-3,4):line(x+i*22,353,x+i*22,749,'#6387B5',.28,.12)
for x,a in zip(columns,attempts):
 ok=a['accepted'];g=a['request']['glyph'];c=teal if ok else sun
 glyph(x-43,324,g,29,c)
 text(x-16,320,'t = '+str(a['sequence']),11.2,ink,'M')
 text(x-16,337,SYMBOLS[g]['pinyin']+' · '+{'日':'sun','月':'moon','明':'bright'}[g],10.8,c,'R')
 if ok:
  for j in range(-15,16):
   dx=(j/15)*42
   line(x+dx,411,x+dx,702,teal,.62,.05+.044*math.cos(j*.25))
  for k in [490,632]:
   line(x,k-25,x,k+25,c,.9,.33)
   dot(x,k,3,c,.13);dot(x,k,1.05,c)
 else:
  C.setDash(2,4);line(x,356,x,679,sun,.7,.31);C.setDash()
for r,y in enumerate(levels):
 c=colors[r]
 text(L,y-26,'r = '+str(r),11,c,'M')
 text(L,y-6,['Attempt','Commit','Prediction'][r],15,ink,'G')
 text(L,y+11,['Input log','Accepted state','Simulation'][r],10.4,sm,'R')
 line(L,y+25,L+76,y+25,c,1.2,.7)
# Orthographic projection of every byte, including padding.
read_count=0
for (tt,r),p in frames.items():
 x=columns[tt-1];y=levels[r];Z=p['shape'][2];c=colors[r]
 zstep=5.1
 def project(a,b,k):
  return (x+(a-b)*8.2+.38*(k-(Z-1)/2),y-10+(a+b-7)*3.5-(k-(Z-1)/2)*zstep)
 halo(x,y-10,111,92,c,.26)
 for k in [0,Z-1]:
  corners=[project(a,b,k) for a,b in ((0,0),(7,0),(7,7),(0,7))]
  for (X,Y),(u,v) in zip(corners,corners[1:]+corners[:1]):
   line(X,Y,u,v,c,1.9,.08);line(X,Y,u,v,c,.7,.76)
 for a,b in ((0,0),(0,7),(7,7),(7,0)):line(*project(a,b,0),*project(a,b,Z-1),c,.6,.78)
 for k in range(Z):
  if 0<k<Z-1:
   for a in (0,7):
    line(*project(a,0,k),*project(a,7,k),c,.24,.29)
    line(*project(0,a,k),*project(7,a,k),c,.24,.29)
  for b in range(8):
   for a in range(8):
    value=verified.voxel(tt,r,a,b,k)
    assert p['voxels'][a+8*b+64*k]==value
    read_count+=1
    X,Y=project(a,b,k);v=value/255
    dot(X,Y,3.3+v*1.3,c,.025+v*.087)
    dot(X,Y,.62+v*1.05,c,.32+.67*v)
    if value>150:dot(X,Y,.4+v*.38,'#FFFFFF',.83)
 low=y-10+24.5+(Z-1)*zstep/2
 text(x,low+16,str(len(p['voxels']))+' B',10.5,sm,'M','mid')
assert read_count==4224
for y in (419,559):
 x=columns[1]
 C.setDash(2,3)
 for i,j in ((1,1),(-1,1),(1,-1),(-1,-1)):
  line(x+51*i,y-10,x,y-10+21*j,sun,.9,.5)
 C.setDash()
 text(x,y-7,'absent',11,sun,'M','mid')
line(L,769,R,769)
text(L,800,'Why does the second column have two gaps?',18.5,ink,'G')
text(L,825,'The second request has an invalid time step. The archive stores the attempt alone.',13,sm)
text(L,845,'The third request repeats the moon glyph with a valid time step, so all three frames appear.',13,sm)
text(L,871,'Brightness encodes each byte value (0–255). Frame sizes include padding. All four attempts use synthetic inputs.',10.6,teal)
line(L,890,R,890)
for xx,count,what,note,col in [
 (L,'25','Lean theorems','19 axiom-free · 6 use axioms',blue),
 (239,'46','Arithmetic records','251 leading minors bounded',teal),
 (441,'167','Rejected controls','132 baseline + 30 + 5',lilac),
 (639,'106','References','33 local · 73 external',sun)]:
 text(xx,936,count,36,col,'G')
 text(xx,957,what,13.1,ink,'B')
 text(xx,978,note,10.5,sm)
line(L,999,R,999)
text(L,1031,'Finite checks on archived evidence',18,ink,'G')
text(L,1054,'These checks depend on the supplied inputs. We claim no Millennium Prize solution.',11.6,sm)
text(L,1086,'PAPER PDF    /    SHA-256    /    '+str(len(doc))+' PAGES',11.5,teal,'M')
text(L,1108,digest,10.8,ink,'M')
text(L,1133,'DOI   10.5281/zenodo.25700889',14,teal,'B',url=payload)
text(L+290,1133,'Paper, code and evidence on Zenodo',11,sm,url=payload)
text(L,1161,'Toni Mladenovski    /    ORCID 0009-0009-8343-662X',10.4,dim,'M',url='https://orcid.org/0009-0009-8343-662X')
mat=cv2.QRCodeEncoder_create().encode(payload)
mat=cv2.copyMakeBorder(mat,4,4,4,4,cv2.BORDER_CONSTANT,value=255)
qr=cv2.resize(mat,None,fx=20,fy=20,interpolation=cv2.INTER_NEAREST)
size=128;qx=R-size;top=1019
C.drawImage(ImageReader(Image.fromarray(qr)),qx,H-top-size,size,size)
C.linkURL(payload,(qx,H-top-size,qx+size,H-top),relative=0,thickness=0)
text(qx+size/2,1162,'SCAN FOR DOI',10.4,teal,'M','mid',url=payload)
C.showPage();C.save()
pdoc=fitz.open(out)
page=pdoc[0]
pix=page.get_pixmap(dpi=240,alpha=False)
png=out.with_suffix('.png')
pix.save(png)
clip=fitz.Rect(qx-4,top-4,qx+size+4,top+size+4)
for label,rgb in [('PDF',page.get_pixmap(matrix=fitz.Matrix(4,4),clip=clip)),('PNG',fitz.Pixmap(str(png)))]:
 a=np.frombuffer(rgb.samples,dtype=np.uint8).reshape(rgb.height,rgb.width,3)
 if label=='PNG':
  f=rgb.width/W
  a=a[int((top-4)*f):int((top+size+4)*f),int((qx-4)*f):int((qx+size+4)*f)].copy()
 res,_,_=cv2.QRCodeDetector().detectAndDecode(a)
 assert res==payload,(res,payload)
 print(label,'QR verified',res)
print('Data bytes verified:',read_count,'/ 4224')
