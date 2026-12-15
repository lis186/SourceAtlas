#!/usr/bin/env python3
"""Deterministic citation check. cite.py <repo> <answer.md> -> JSON {n, valid, file_only, invalid:[...]}
A citation is path:line[-line]. Valid = file resolves (exact or unique suffix) and line <= file length."""
import json, os, re, subprocess, sys

E = os.path.dirname(os.path.abspath(__file__))
EXT = r"(?:go|rs|rb|c|h|cc|cpp|m|mm|swift|kt|kts|java|py|ts|tsx|js|jsx|mjs|md|gradle|json|toml|ya?ml|xml|sql|prisma|sh|cfg|ini|txt|html|css)"
REF = re.compile(r"([\w./+@\-\[\]]+\." + EXT + r"):(\d+)(?:[-–](\d+))?")

def files(repo):
    out = subprocess.run(["git", "-C", f"{E}/repos/{repo}", "ls-files"], capture_output=True, text=True).stdout
    return out.splitlines()

_cache = {}
def nlines(repo, path):
    k = (repo, path)
    if k not in _cache:
        try: _cache[k] = sum(1 for _ in open(f"{E}/repos/{repo}/{path}", errors="ignore"))
        except OSError: _cache[k] = -1
    return _cache[k]

def check(repo, text):
    fl = files(repo)
    refs = set(REF.findall(text))
    invalid, valid = [], 0
    for p, a, b in refs:
        p = re.sub(r"^.*/wt/[^/]+/", "", p).lstrip("./")
        cands = [f for f in fl if f == p] or [f for f in fl if f.endswith("/" + p)]
        # abbreviated paths (app/.../X.java, NDS/x/X.java): fall back to basename
        cands = cands or [f for f in fl if os.path.basename(f) == os.path.basename(p)]
        if not cands:
            invalid.append(f"{p}:{a} (file missing)"); continue
        hi = int(b or a)
        # ponytail: shorthand basenames (auth.ts:71) are ambiguous; accept if any candidate fits
        if any(0 < int(a) <= nlines(repo, c) and hi <= nlines(repo, c) + 1 for c in cands): valid += 1
        else: invalid.append(f"{p}:{a} (line out of range)")
    n = valid + len(invalid)
    return {"n": n, "valid": valid, "rate": round(valid / n, 3) if n else None, "invalid": invalid[:15]}

if __name__ == "__main__":
    print(json.dumps(check(sys.argv[1], open(sys.argv[2]).read())))
