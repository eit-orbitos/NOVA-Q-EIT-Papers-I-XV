"""R02 bounded canonical reader and pinned synthetic admission profile.
The roots are caller-supplied anchors, not authenticated signatures.
No scientific receipt or external deployment is supported.
"""
import json, math, hashlib, copy
from types import MappingProxyType
import evidence_gate as old
import hspace_v04 as hs
PROFILE_ROOT = "975e53b38d8b27d6a092b930fb55d7d8edc5dda25de923e7d7a74e92c737ab6e"
GATE_LIMIT = 65536
SPACE_LIMIT = 8 * 1024 * 1024
MAX_DEPTH = 48
class AuditError(ValueError): pass
def pairs(xs):
    out = {}
    for k,v in xs:
        if k in out: raise AuditError("duplicate key")
        out[k]=v
    return out
def integer(s):
    if len(s)>21: raise AuditError("integer width")
    return int(s)
def floating(s):
    v=float(s)
    if not math.isfinite(v): raise AuditError("nonfinite")
    return v
def constant(s): raise AuditError("nonfinite")
def parse(raw,limit):
    if type(raw) is not bytes or not 1<=len(raw)<=limit:
        raise AuditError("byte limit")
    try:
        decoded=raw.decode("utf-8",errors="strict")
        # Depth cap before recursive parser; ignores brackets inside strings.
        d=0; quoted=False; escaped=False
        for c in decoded:
            if quoted:
                if escaped: escaped=False
                elif c=="\\": escaped=True
                elif c=='"': quoted=False
            elif c=='"': quoted=True
            elif c in "[{":
                d+=1
                if d>MAX_DEPTH: raise AuditError("depth")
            elif c in "]}": d-=1
        obj=json.loads(decoded,object_pairs_hook=pairs,parse_int=integer,
                       parse_float=floating,parse_constant=constant)
        if type(obj) is not dict or old.canonical(obj)!=raw:
            raise AuditError("not canonical object")
        return obj
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError) as e:
        raise AuditError("invalid JSON") from e
def raw_hash(raw): return hashlib.sha256(raw).hexdigest()
def check_gate(raw,expected):
    try:
        obj=parse(raw,GATE_LIMIT)
        # Expected profile is a separate pinned constant, not provided by packet.
        if not old.is_hash(expected) or expected!=PROFILE_ROOT:
            return False
        return (raw_hash(raw)==expected and obj==old.fixture()
                and old.check(obj,expected))
    except (AuditError,KeyError,TypeError,AttributeError,IndexError,RecursionError):
        return False
class VerifiedSpace:
    """Snapshot only; no mutable input dictionary retained."""
    __slots__=("_frames","archive_bytes","_sealed")
    def __init__(self,raw,space_root,archive_root):
        if not old.is_hash(space_root) or not old.is_hash(archive_root):
            raise AuditError("anchor format")
        try:
            s=parse(raw,SPACE_LIMIT)
            if raw_hash(raw)!=space_root: raise AuditError("space root")
            a=hs.check_space(s,space_root,archive_root)
            # All entries independently parsed before snapshot construction.
            frames={(f["t"],f["r"]): (f["packet"]["shape"][2],
                    bytes(f["packet"]["voxels"])) for f in s["frames"]}
            object.__setattr__(self,"_frames",MappingProxyType(frames))
            object.__setattr__(self,"archive_bytes",hs.canon(a))
            object.__setattr__(self,"_sealed",True)
        except (ValueError,KeyError,TypeError,IndexError,AttributeError,
                OverflowError,RecursionError,UnicodeError) as e:
            raise AuditError("invalid space") from e
    def __setattr__(self,name,value): raise AttributeError("immutable snapshot")
    def voxel(self,t,r,x,y,z):
        if any(type(v) is not int for v in (t,r,x,y,z)):
            raise AuditError("coordinate type")
        if not (1<=t<=4096 and 0<=r<=2 and 0<=x<8 and 0<=y<8 and z>=0):
            raise AuditError("coordinate range")
        if (t,r) not in self._frames: raise AuditError("absent relation")
        depth,data=self._frames[t,r]
        if z>=depth: raise AuditError("z bound")
        return data[x+8*y+64*z]
def rebind(b):
    """Adversarial consistency oracle: regenerate all receipts on forged claims."""
    b["receipts"]=[]; b["artifacts"]={}
    for c in b["claims"]:
        for k in old.KINDS:
            blob={"label":"SYNTHETIC_ONLY","kind":k,"claim":old.digest(c)}
            h=old.digest(blob);b["artifacts"][h]=blob
            b["receipts"].append({"claim":old.digest(c),"kind":k,"status":"PASS","artifact":h})
    return b
def run():
    f=old.fixture();raw=old.canonical(f)
    assert old.digest(f)==PROFILE_ROOT and check_gate(raw,PROFILE_ROOT)
    results=[]
    for name in ("fake_source","fake_statement","fake_run","fake_edges",
                 "nonstring_run","integer_run"):
        b=copy.deepcopy(f)
        if name=="fake_source": b["claims"][0]["source"]="a"*64
        elif name=="fake_statement":b["claims"][0]["statement"]="b"*64
        elif name=="fake_run":
            for c in b["claims"]: c["run"]="FORGED"
        elif name=="fake_edges":
            for c in b["claims"]:c["input"]=c["output"]="c"*64
        elif name=="nonstring_run":
            for c in b["claims"]: c["run"]=None
        else:
            for c in b["claims"]: c["run"]=17
        rebind(b);h=old.digest(b)
        old_pass=old.check(b,h)
        assert old_pass and not check_gate(old.canonical(b),h)
        assert not check_gate(old.canonical(b),PROFILE_ROOT)
        results.append({"case":name,"R01_with_replaced_anchor":"ACCEPT",
                        "R02_with_replaced_anchor":"REJECT"})
    malformed=[("duplicate_key",raw[:-1]+b',"mode":"SYNTHETIC_ONLY"}'),
        ("whitespace",b" "+raw),("bad_utf8",b'{"x":"\xff"}'),
        ("nonfinite",b'{"x":NaN}'),("overflow_float",b'{"x":1e999}'),
        ("overflow_integer",b'{"x":'+b'9'*22+b'}'),
        ("nonobject",b"[]"),("deep",b'{"x":'+b'['*49+b'0'+b']'*49+b'}'),
        ("oversize",b' '* (GATE_LIMIT+1)),("malformed",raw[:-1]),
        ("wrong_anchor",raw)]
    for name,b in malformed:
        assert not check_gate(b,raw_hash(b) if name!="wrong_anchor" else "0"*64)
        results.append({"case":name,"R02":"REJECT"})
    parent=hs.demo();s=parent["space"];sr=parent["space_trust"];ar=parent["archive_trust"]
    v=VerifiedSpace(hs.canon(s),sr,ar);count=0
    for f in s["frames"]:
        p=f["packet"]
        for z in range(p["shape"][2]):
            for y in range(8):
                for x in range(8):
                    assert v.voxel(f["t"],f["r"],x,y,z)==p["voxels"][x+8*y+64*z]
                    count+=1
    # R01 unchecked access returns mutated byte; R02 rejects before exposing.
    bad=copy.deepcopy(s);bad["frames"][0]["packet"]["voxels"][0]^=1
    assert hs.voxel_at(bad,1,0,0,0,0)!=v.voxel(1,0,0,0,0)
    spaces=[("voxel_mutation",hs.canon(bad),sr,ar),
            ("voxel_rehash",hs.canon(bad),hs.hash_obj(bad),ar),
            ("duplicate_space_key",hs.canon(s)[:-1]+b',"model":"NOVA_Q_CA_LANG_BSD_HSPACE_V0.4"}',sr,ar),
            ("wrong_archive_anchor",hs.canon(s),sr,"0"*64)]
    for name,mutate in [("packet_not_dict",lambda b:b["frames"][0].update(packet=[])),
                       ("missing_packet_hash",lambda b:b["frames"][0]["packet"].pop("sha256")),
                       ("wrong_relation",lambda b:b["frames"][0].update(r=2)),
                       ("missing_frame",lambda b:b["frames"].pop(0))]:
        b=copy.deepcopy(s);mutate(b);spaces.append((name,hs.canon(b),hs.hash_obj(b),ar))
    for name,b,h,a in spaces:
        try: VerifiedSpace(b,h,a)
        except AuditError:results.append({"case":name,"R02":"REJECT"})
        else:raise AssertionError(name)
    for coords in [(True,0,0,0,0),(1,0,8,0,0),(1,0,0,0,-1),
                   (1,0,0,0,100000),(2,1,0,0,0)]:
        try:v.voxel(*coords)
        except AuditError:results.append({"case":"address "+str(coords),"R02":"REJECT"})
        else:raise AssertionError(coords)
    # Source mutation after verification cannot alter the immutable snapshot.
    old_byte=v.voxel(1,0,0,0,0);s["frames"][0]["packet"]["voxels"][0]^=1
    assert v.voxel(1,0,0,0,0)==old_byte
    return {"profile_root":PROFILE_ROOT,"profile_positive":1,"verified_voxels":count,
            "snapshot_mutation_isolated":True,"cases":results}
if __name__=="__main__":
    from pathlib import Path
    Path(__file__).resolve().parents[1].joinpath("logs").mkdir(parents=True,exist_ok=True)
    from pathlib import Path
    r=run();Path(__file__).resolve().parents[1].joinpath("logs/gate_r02.json").write_text(json.dumps(r,indent=2))
    print("R02:",len(r["cases"]),"rejection cases;",r["verified_voxels"],"verified voxel reads; 6 R01 rebind accepts reproduced")
