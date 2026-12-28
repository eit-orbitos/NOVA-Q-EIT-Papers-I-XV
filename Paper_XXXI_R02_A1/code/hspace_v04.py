"""CA-LANG experimental digital voxel transport; no physical holography."""
import hashlib, json, math, struct, unicodedata
from itertools import product
MODEL='NOVA_Q_CA_LANG_BSD_TRANSCEIVER_V0.2'
MAX_BYTES=65536
SYMBOLS={'日':{'id':'SOL-001','pinyin':'rì','meaning':'sun/day'},
         '月':{'id':'LUN-001','pinyin':'yuè','meaning':'moon/month'},
         '明':{'id':'MING-001','pinyin':'míng','meaning':'bright/clear','components':['SOL-001','LUN-001']}}
def canon(v): return json.dumps(v,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def digest(b): return hashlib.sha256(b).hexdigest()
def hash_obj(v): return digest(canon(v))
CODEBOOK_HASH=hash_obj(SYMBOLS)
def input_ok(glyph,x,dt):
    return type(glyph) is str and glyph in SYMBOLS and type(x) in (float,int) and type(dt) in (float,int) and -1000000<=x<=1000000 and 0<dt<=1000
def initial():return {'step':0,'signal':0.0,'memory':0.0,'oscillation':0.0}
def transition(s,glyph,x,dt):
    if not input_ok(glyph,x,dt):raise ValueError('invalid input')
    o=math.sin(s['oscillation']+x*dt)
    m=math.tanh(0.7*s['memory']+0.3*x+0.2*o)
    return {'step':s['step']+1,'signal':float(x),'memory':m,'oscillation':o}, {'kind':'SIMULATION_PREDICTION','value':math.tanh(0.7*m+0.2*math.sin(o))}
def record(prev_hash,body):
    content={'previous_sha256':prev_hash,'body':body}
    return {**content,'sha256':hash_obj(content)}
class Transceiver:
    def __init__(self):
        self.state=initial(); self.attempts=[];self.committed=[];self.derived=[]
    def submit(self,glyph,x,dt=1.0,decision='PASS'):
        # All attempts must be JSON serializable; malformed/nonfinite transport fails before append.
        request={'glyph':glyph,'signal':x,'dt':dt,'decision':decision}
        canon(request)
        allowed=decision=='PASS' and input_ok(glyph,x,dt)
        body={'sequence':len(self.attempts)+1,'request':request,'accepted':allowed}
        a=record(self.attempts[-1]['sha256'] if self.attempts else None,body)
        self.attempts.append(a)
        if not allowed:return False
        new,echo=transition(self.state,glyph,x,dt)
        c=record(self.committed[-1]['sha256'] if self.committed else None,{'sequence':new['step'],'attempt_sha256':a['sha256'],'request':request,'symbol_id':SYMBOLS[glyph]['id'],'state_before':self.state,'state_after':new})
        self.committed.append(c);self.state=new
        self.derived.append({'commit_sha256':c['sha256'],'future_echo':echo})
        return True
    def archive(self):
        return {'model':MODEL,'codebook_sha256':CODEBOOK_HASH,'attempts':self.attempts,'committed':self.committed,'derived':self.derived,'final_state':self.state}
def verify_archive(archive,expected_sha256):
    try:
        if hash_obj(archive)!=expected_sha256:return False
        if archive['model']!=MODEL or archive['codebook_sha256']!=CODEBOOK_HASH:return False
        t=Transceiver()
        for a in archive['attempts']:
            r=a['body']['request']; t.submit(r['glyph'],r['signal'],r['dt'],r['decision'])
        return canon(t.archive())==canon(archive)
    except (ValueError,KeyError,TypeError,OverflowError):return False
def encode_voxels(archive):
    payload=canon(archive)
    if not 1<=len(payload)<=MAX_BYTES:raise ValueError('payload outside bound')
    # One byte per voxel, plane-major order. Geometry alone is not the data.
    n=len(payload); z=(n+63)//64
    return {'model':MODEL,'shape':[8,8,z],'length':n,'order':'index=x+8*y+64*z','archive_sha256':digest(payload),'voxels':list(payload)+[0]*(64*z-n)}
def decode_voxels(packet,expected_sha256):
    try:
        if type(packet) is not dict or set(packet)!= {'model','shape','length','order','archive_sha256','voxels'}:raise ValueError('schema')
        if packet['model']!=MODEL or packet['order']!='index=x+8*y+64*z':raise ValueError('format')
        n=packet['length']; v=packet['voxels']
        if type(n) is not int or not 1<=n<=MAX_BYTES or packet['shape']!=[8,8,(n+63)//64] or type(v) is not list or len(v)!=64*((n+63)//64):raise ValueError('shape')
        if any(type(x) is not int or not 0<=x<=255 for x in v) or any(v[n:]):raise ValueError('voxel range or padding')
        raw=bytes(v[:n])
        if digest(raw)!=expected_sha256 or packet['archive_sha256']!=expected_sha256:raise ValueError('trusted archive digest mismatch')
        a=json.loads(raw)
        if canon(a)!=raw or not verify_archive(a,expected_sha256):raise ValueError('semantic replay failed')
        return a
    except (KeyError,TypeError,UnicodeError,OverflowError) as e:raise ValueError('invalid packet') from e
def unordered_projection(word):
    # Abstract Paper XXVIII control, not the manuscript's complex-field encoder.
    return tuple(sorted(tuple(sorted(word[k:k+2])) for k in range(0,len(word)-1,2)))
def phase_forward(v): x,y,z=v;return (z,x,y)
def phase_backward(v): x,y,z=v;return (y,z,x)
def label_encode(index,mark):
    if type(index) is not int or not 0<=index<9999 or type(mark) is not int or mark not in (0,1):raise ValueError('label range')
    return 2*index+mark
def label_decode(code):
    if type(code) is not int or not 0<=code<19998:raise ValueError('code range')
    return divmod(code,2)
def example():
    t=Transceiver()
    t.submit('日',0.3);t.submit('月',0.6,'bad');t.submit('月',0.6);t.submit('明',0.9)
    return t.archive()

# V0.3 reversible transport (preserved algorithm)
PACKET_MODEL = 'NOVA_Q_CA_LANG_BSD_TRANSCEIVER_V0.3'
LIMIT = 65536
ORDER = 'index=x+8*y+64*z'
def forward(x,y,z):
    x=(x+y*y)%256
    y=(y+z*z)%256
    z=(z+x*x)%256
    return x,y,z
def inverse(x,y,z):
    z=(z-x*x)%256
    y=(y-z*z)%256
    x=(x-y*y)%256
    return x,y,z
def digest(b): return hashlib.sha256(b).hexdigest()
def encode_raw(data):
    if type(data) is not bytes or not 1<=len(data)<=LIMIT:raise ValueError('invalid data')
    n=len(data); size=((n+191)//192)*192
    raw=data+b'\0'*(size-n)
    out=[]
    for i in range(0,size,3):out.extend(forward(*raw[i:i+3]))
    return {'model':PACKET_MODEL,'shape':[8,8,size//64],'length':n,'order':ORDER,'sha256':digest(data),'voxels':out}
def decode_raw(packet,expected):
    if type(packet) is not dict or set(packet)!= {'model','shape','length','order','sha256','voxels'}:raise ValueError('schema')
    if type(expected) is not str or len(expected)!=64 or any(c not in '0123456789abcdef' for c in expected):raise ValueError('trust anchor')
    if packet['model']!=PACKET_MODEL or packet['order']!=ORDER:raise ValueError('model/order')
    n=packet['length']
    if type(n) is not int or not 1<=n<=LIMIT:raise ValueError('length')
    size=((n+191)//192)*192; shape=packet['shape'];v=packet['voxels']
    if type(shape) is not list or any(type(a) is not int for a in shape) or shape!=[8,8,size//64]:raise ValueError('shape')
    if type(v) is not list or len(v)!=size or any(type(a) is not int or not 0<=a<=255 for a in v):raise ValueError('voxels')
    out=bytearray()
    for i in range(0,size,3):out.extend(inverse(*v[i:i+3]))
    if any(out[n:]):raise ValueError('padding')
    data=bytes(out[:n])
    if digest(data)!=expected or packet['sha256']!=expected:raise ValueError('digest')
    return data
def encode_archive(a,expected):
    if not verify_archive(a,expected):raise ValueError('invalid archive')
    return encode_raw(canon(a))
def decode_archive(p,expected):
    data=decode_raw(p,expected)
    a=json.loads(data)
    if canon(a)!=data or not verify_archive(a,expected):raise ValueError('archive replay')
    return a

# V0.4 — sparse five-coordinate address space (x,y,z,t,r).
# t is the attempt index, not a physical time coordinate.
# r=0 attempt, r=1 committed state, r=2 simulated prediction.
SPACE_MODEL='NOVA_Q_CA_LANG_BSD_HSPACE_V0.4'
ROLES=['ATTEMPT','COMMITTED','SIMULATED_PREDICTION']
def frame(t,r,record):
    raw=canon({'t':t,'r':r,'record':record})
    return {'t':t,'r':r,'packet':encode_raw(raw)}
def pack_hspace(a,archive_trust):
    if not verify_archive(a,archive_trust):raise ValueError('archive trust/replay')
    if len(a['attempts'])>4096:raise ValueError('too many attempts')
    fs=[];cursor=0
    for i,at in enumerate(a['attempts'],1):
        fs.append(frame(i,0,at))
        if at['body']['accepted']:
            fs.append(frame(i,1,a['committed'][cursor]))
            fs.append(frame(i,2,a['derived'][cursor]));cursor+=1
    return {'model':SPACE_MODEL,'relations':ROLES.copy(),'archive_sha256':archive_trust,
      'header':{k:a[k] for k in ('model','codebook_sha256','final_state')},'frames':fs}
def check_space(space,space_trust,archive_trust):
    if type(space) is not dict or set(space)!= {'model','relations','archive_sha256','header','frames'}:raise ValueError('space schema')
    if space['model']!=SPACE_MODEL or space['relations']!=ROLES or space['archive_sha256']!=archive_trust or digest(canon(space))!=space_trust:raise ValueError('space anchor')
    if type(space['frames']) is not list or len(space['frames'])>12288:raise ValueError('frame count')
    if type(space['header']) is not dict or set(space['header'])!={'model','codebook_sha256','final_state'}:raise ValueError('header')
    a={**space['header'],'attempts':[],'committed':[],'derived':[]}
    prev=(0,2); active=None; pending=[]
    for f in space['frames']:
        if type(f) is not dict or set(f)!={'t','r','packet'}:raise ValueError('frame')
        t,r=f['t'],f['r']
        if type(t) is not int or type(r) is not int or not 1<=t<=4096 or r not in (0,1,2) or (t,r)<=prev:raise ValueError('address')
        p=f['packet']; raw=decode_raw(p,p['sha256'])
        obj=json.loads(raw)
        if set(obj)!={'t','r','record'} or canon(obj)!=raw or type(obj['t']) is not int or type(obj['r']) is not int or (obj['t'],obj['r'])!=(t,r):raise ValueError('frame binding')
        rec=obj['record']
        if r==0:
            if pending or t!=len(a['attempts'])+1:raise ValueError('missing relation or step')
            a['attempts'].append(rec)
            active=t; pending=[1,2] if rec['body']['accepted'] is True else []
        else:
            if t!=active or not pending or r!=pending.pop(0):raise ValueError('relation order')
            a['committed' if r==1 else 'derived'].append(rec)
        prev=(t,r)
    if pending or not verify_archive(a,archive_trust):raise ValueError('semantic replay')
    return a
def voxel_at(space,t,r,x,y,z):
    if any(type(v) is not int for v in (t,r,x,y,z)) or not (1<=t<=4096 and 0<=r<=2 and 0<=x<8 and 0<=y<8 and z>=0):raise ValueError('coordinates')
    for f in space['frames']:
        if (f['t'],f['r'])==(t,r):
            p=f['packet']
            if z>=p['shape'][2]:raise ValueError('z bound')
            return p['voxels'][x+8*y+64*z]
    raise KeyError('absent relation')
def demo():
    a=example();h=hash_obj(a);s=pack_hspace(a,h)
    return {'space':s,'space_trust':hash_obj(s),'archive_trust':h}
if __name__=='__main__':
    from pathlib import Path
    d=demo();a=check_space(d['space'],d['space_trust'],d['archive_trust'])
    print('archive root:',d['archive_trust'],'space root:',d['space_trust'])
    print('frames:',len(d['space']['frames']),'voxels:',sum(len(f['packet']['voxels']) for f in d['space']['frames']))
    Path('hspace_demo.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
