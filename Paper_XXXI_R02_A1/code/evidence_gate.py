"""Independent proposed V0.5 local receipt gate. Not a scientific oracle."""
import hashlib, json, copy
ROLES=("BSD","RH","YM","NS","TOPOLOGY","HODGE","WITNESS")
KINDS=("proof","enclosure","replay")
def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,
                      allow_nan=False,separators=(",",":")).encode()
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()
def is_hash(x):
    return type(x) is str and len(x)==64 and all(c in '0123456789abcdef' for c in x)
def fixture():
    # A synthetic identity chain, not a scientific implication between domains.
    claims=[]; receipts=[]; blobs={}
    for i,role in enumerate(ROLES):
        claim={"role":role,"run":"SYNTHETIC-001","source":digest({"role":role}),
               "statement":digest({"statement":"identity control","role":role}),
               "input":digest({"label":i}),"output":digest({"label":(i+1)%7})}
        claims.append(claim)
        for kind in KINDS:
            blob={"label":"SYNTHETIC_ONLY","kind":kind,"claim":digest(claim)}
            key=digest(blob); blobs[key]=blob
            receipts.append({"claim":digest(claim),"kind":kind,
                             "status":"PASS","artifact":key})
    return {"mode":"SYNTHETIC_ONLY","claims":claims,"receipts":receipts,"artifacts":blobs}
def check(bundle, trusted):
    try:
        if not is_hash(trusted) or digest(bundle)!=trusted: return False
        if set(bundle)!={"mode","claims","receipts","artifacts"}:return False
        if bundle["mode"]!="SYNTHETIC_ONLY":return False
        claims,rs,blobs=(bundle[k] for k in ("claims","receipts","artifacts"))
        if type(claims) is not list or type(rs) is not list or type(blobs) is not dict:return False
        if len(claims)!=7 or len(rs)!=21 or len(blobs)!=21:return False
        if tuple(c["role"] for c in claims)!=ROLES:return False
        if len({c["run"] for c in claims})!=1:return False
        used=set()
        for i,c in enumerate(claims):
            if set(c)!={"role","run","source","statement","input","output"}:return False
            if any(not is_hash(c[k]) for k in ("source","statement","input","output")):return False
            if c["output"]!=claims[(i+1)%7]["input"]:return False
            cd=digest(c)
            for j,k in enumerate(KINDS):
                r=rs[3*i+j];a=r["artifact"]
                if set(r)!={"claim","kind","status","artifact"}:return False
                if r["claim"]!=cd or r["kind"]!=k or r["status"]!="PASS":return False
                if a in used or not is_hash(a) or a not in blobs:return False
                b=blobs[a]
                if b!={"label":"SYNTHETIC_ONLY","kind":k,"claim":cd} or digest(b)!=a:return False
                used.add(a)
        return used==set(blobs)
    except (ValueError,KeyError,TypeError,IndexError,AttributeError):
        return False
def test_gate():
    source=fixture(); assert check(source,digest(source))
    modes=["missing","unknown","fail","wrong_claim","wrong_artifact","wrong_kind"]
    outcomes={m:0 for m in modes}
    for i in range(21):
        for m in modes:
            b=copy.deepcopy(source);r=b["receipts"][i]
            if m=="missing": b["receipts"].pop(i)
            elif m=="unknown":r["status"]="UNKNOWN"
            elif m=="fail":r["status"]="FAIL"
            elif m=="wrong_claim":r["claim"]="0"*64
            elif m=="wrong_artifact":r["artifact"]="0"*64
            elif m=="wrong_kind":r["kind"]="invalid"
            assert not check(b,digest(b)),(i,m)
            outcomes[m]+=1
    extra={}
    for m in ("duplicate","reorder","broken_edge","artifact_content","wrong_root","scientific_mode"):
        b=copy.deepcopy(source)
        if m=="duplicate":b["receipts"].append(b["receipts"][0])
        elif m=="reorder":b["receipts"][0],b["receipts"][1]=b["receipts"][1],b["receipts"][0]
        elif m=="broken_edge":b["claims"][0]["output"]="0"*64
        elif m=="artifact_content":next(iter(b["artifacts"].values()))["label"]="forged"
        elif m=="scientific_mode":b["mode"]="SCIENTIFIC"
        root=digest(b) if m!="wrong_root" else "0"*64
        assert not check(b,root),m
        extra[m]=True
    return {"positive":1,"position_mutations":sum(outcomes.values()),"by_mode":outcomes,
            "structural_mutations":len(extra),"extra":extra,"root":digest(source)}
if __name__=="__main__":
    print(json.dumps(test_gate(),indent=2))
