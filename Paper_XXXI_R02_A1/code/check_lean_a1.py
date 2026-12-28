"""Run the R02 controls in a fresh directory and validate their actual output.
The nine exact result pins and the timing-normalized unit-test pin are from
Paper_XXXI_R02_CODE_AND_EVIDENCE.zip, SHA-256
994a13e1f3317e23a596696133e68722cb2fb95266c2423c5d72bbd266d11c17.
The two per-file negative pins are the exact diagnostics in the same archive.
"""
from pathlib import Path
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "lean.log": "12e43dcae7a21495fc7deef2c4fef7496f4f6325a6f25c0524f407db58892373",
    "lean_r02.log": "71ca0447ff0ace621872da8f2af95f450ee7bb843a325b33e3dc99713b1870d8",
    "lean_negative.log": "002aa8c6c62d3f897911af74d63d087b2f6c431ea20ec13a9445dcc310002d10",
    "experiments.log": "4bbdb0dc5b2a60c935d398b439e20a29e13f7b388b6adeaf519e72a50ed349fc",
    "numeric_r02.log": "977820e260f5aa6b4d0fcbccfe1a7423f013f79a8b1bbc124d7167d857c53596",
    "audit_gate_r02.log": "a01918bd71fc9bf7aa3630f8c117b5b5a10ecb188e821bba8b488ac3a343ce43",
    "results.json": "ce7ae5ae8770f081ddf80fa1465fa7d5aee9f0e7686c2cbd9e0e897f1d146e39",
    "numeric_r02.json": "bb9f79d9da3c93c6e3758a1f66e7b980a914ed396cb3aadd3fce522805941956",
    "gate_r02.json": "ffcd70ca230d22599e82303605a90b984955491931dd5d34ad210cb4c62311ad",
}
FALSE = {
    "FalseAddress": "ca4d0a73dba0be38cfa123055ee642a9f5c0f7f582f136c9662018131bbdf0b0",
    "FalseQuantifier": "abfd51af5be3cd2b2a64b9233d439ad217bcdac91cb1ae957c733970d08e9ed7",
}
UNIT_PIN = "fe4f1a5aab12c7212430bb9d353b42ddd34102bc6fa0b8673e1b0bdf6cd4bc7e"

def require(ok, msg):
    if not ok:
        raise SystemExit("FAIL: " + msg)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def check_positive(name, data, count):
    require(b"sorryAx" not in data, name + " depends on sorryAx")
    require(len(data.splitlines()) == count, name + " has an unexpected declaration count")
    require(digest(data) == PINS[name], name + " differs from the reviewed axiom list")

def check_negative(name, data, exit_code):
    require(exit_code == 1, name + " unexpected exit code " + str(exit_code))
    require(b"tactic 'decide' proved that the proposition" in data
            and data.endswith(b"is false\n"), name + " wrong failure mode")
    require(digest(data) == FALSE[name], name + " wrong file-specific diagnostic")

def main():
    out = ROOT / "logs"
    out.mkdir(exist_ok=True)
    done = out / "clean_reproduction.log"
    done.unlink(missing_ok=True)
    require(__debug__ and not sys.flags.optimize, "Python assertions must be enabled")
    os.environ.pop("PYTHONOPTIMIZE", None)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for key in ("PAPER_I_SUPPLEMENT", "PAPER_II_SUPPLEMENT"):
        if key in os.environ:
            os.environ[key] = str(Path(os.environ[key]).resolve())
    lean = shutil.which(os.environ.get("LEAN") or "lean")
    require(lean is not None, "Lean executable missing")
    lean = str(Path(lean).absolute())
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    require("version 4.20.0," in version and "77cfc4d1a4f6" in version, "wrong Lean build")
    with tempfile.TemporaryDirectory(prefix="r02-a1-") as tmp:
        work = Path(tmp)
        shutil.copytree(ROOT / "code", work / "code", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / "source" / "negative", work / "source" / "negative")
        logs = work / "logs"
        figs = work / "figures"
        logs.mkdir()
        figs.mkdir()
        def run(cmd, cwd=work, expected=0):
            proc = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if proc.returncode != expected:
                sys.stderr.buffer.write(proc.stdout)
                raise SystemExit("FAIL: " + " ".join(cmd) + " exit " + str(proc.returncode))
            return proc.stdout
        for module, file, n in [("ProofMemory", "lean.log", 15), ("AuditR02", "lean_r02.log", 10)]:
            data = run([lean, "code/" + module + ".lean"])
            check_positive(file, data, n)
            (logs / file).write_bytes(data)
        require({p.stem for p in (work / "source/negative").glob("*.lean")} == set(FALSE),
                "negative test inventory changed")
        combined = bytearray()
        for name in FALSE:
            path = "source/negative/" + name + ".lean"
            proc = subprocess.run([lean, path], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            check_negative(name, proc.stdout, proc.returncode)
            (logs / (name + ".log")).write_bytes(proc.stdout)
            combined.extend(path.encode() + b"\n" + proc.stdout + b"EXPECTED REJECTION\n")
        (logs / "lean_negative.log").write_bytes(combined)
        for stem in ("experiments", "numeric_r02", "audit_gate_r02"):
            (logs / (stem + ".log")).write_bytes(run([sys.executable, "code/" + stem + ".py"]))
        for file, pin in PINS.items():
            require(digest((logs / file).read_bytes()) == pin, file + " differs from R02")
        tests = run([sys.executable, "-m", "unittest", "-v"], cwd=work / "code")
        normalized = re.sub(rb"Ran 14 tests in [0-9.]+s", b"Ran 14 tests", tests)
        require(digest(normalized) == UNIT_PIN, "unit-test names or outcomes differ")
        (logs / "v04_tests.log").write_bytes(tests)
        for file in ("figures.py","figures_r02.py"):
            run([sys.executable, "code/" + file])
        require(len(list(figs.glob("*.pdf"))) == 9, "expected nine figures")
        (ROOT / "figures").mkdir(exist_ok=True)
        for file in list(logs.iterdir()) + list(figs.glob("*.pdf")):
            shutil.copy2(file, ROOT / file.parent.name / file.name)
    summary = "\n".join([
        "R02-A1 clean run from sources only, Python assertions enabled: PASS",
        "Lean 4.20.0 (77cfc4d1a4f6): 25 exact axiom reports, no sorryAx.",
        "Both negative Lean files separately returned 1 with the intended error.",
        "R02 comparison: nine outputs byte-identical (six logs, three JSON files).",
        "All 14 parent tests matched after excluding elapsed time.",
        "46 records at four Arb precisions, 251 leading minors bounded."])
    done.write_text(summary + "\n", encoding="utf-8")
    print(summary)

if __name__ == "__main__":
    main()
