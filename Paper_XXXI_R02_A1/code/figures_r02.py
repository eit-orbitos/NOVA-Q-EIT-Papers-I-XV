from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"figures";D.mkdir(exist_ok=True)
r=json.loads((ROOT/"logs/numeric_r02.json").read_text())
g=json.loads((ROOT/"logs/gate_r02.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
fig,ax=plt.subplots(1,2,figsize=(8,3.2),layout="constrained")
base=json.loads((ROOT/"logs/results.json").read_text())
from collections import Counter
assert [v["id"] for v in base["bsd"]]==[v["id"] for v in r["bsd"]]
freq=Counter(run["bits"] for data in (base,r) for row in data["bsd"] for run in row["runs"])
bits=sorted(freq)
assert bits==[128,256,512,1024] and set(freq.values())=={46}
ax[0].bar(list(map(str,bits)),[freq[b] for b in bits],color=["#527c96","#527c96","#007f83","#007f83"])
ax[0].set(ylim=(0,57),xlabel="Arb working precision (bits)",ylabel="Archived rows passing",title="BSD source-conditional checks")
for i,b in enumerate(bits):ax[0].text(i,freq[b]+1,str(freq[b]),ha="center",fontsize=10)
labels=["Rebinding","Raw reader","Space / frames","Voxel address","Arithmetic"]
families=[
    "fake_source fake_statement fake_run fake_edges nonstring_run integer_run",
    "duplicate_key whitespace bad_utf8 nonfinite overflow_float overflow_integer nonobject deep oversize malformed wrong_anchor",
    "voxel_mutation voxel_rehash duplicate_space_key wrong_archive_anchor packet_not_dict missing_packet_hash wrong_relation missing_frame"]
ids=[e["case"] for e in g["cases"]]
assert len(set(ids))==len(ids)
assert all(e.get("R02",e.get("R02_with_replaced_anchor"))=="REJECT" for e in g["cases"])
counts=[len(set(s.split()) & set(ids)) for s in families]
counts+=[sum(k.startswith("address ") for k in ids),len(r["corruptions_rejected"])]
assert len(g["cases"])==sum(counts[:-1]) and len(r["corruptions_rejected"])==counts[-1]
ax[1].barh(labels[::-1],counts[::-1],color="#007f83")
ax[1].set(xlim=(0,13),xlabel="Named cases rejected",title="R02 additional adversarial panel")
for i,k in enumerate(counts[::-1]):ax[1].text(k+.2,i,str(k),va="center")
fig.savefig(D/"r02_audit.pdf",bbox_inches="tight")
plt.close(fig)
