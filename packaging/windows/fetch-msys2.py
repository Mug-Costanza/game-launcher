#!/usr/bin/env python3
"""Downloads MSYS2 packages with everything they need, checks each against the package database, and unpacks them.
    fetch-msys2.py CACHE TARGET package...      names without the prefix, such as gtk3
MINGW64 is being retired and no longer has GTK, so this uses UCRT64, which works on Windows 10 and later."""
import concurrent.futures, hashlib, io, os, re, subprocess, sys, tarfile, urllib.request
SITE = "https://repo.msys2.org/mingw/ucrt64/"; PRE = "mingw-w64-ucrt-x86_64-"
cache, target, *want = sys.argv[1:]; os.makedirs(cache, exist_ok=True); os.makedirs(target, exist_ok=True)
def get(name):
    with urllib.request.urlopen(SITE + name, timeout=60) as r: return r.read()
db = f"{cache}/ucrt64.db"
if not os.path.exists(db): open(db, "wb").write(get("ucrt64.db"))
raw = subprocess.run(["zstd", "-dcq", db], capture_output=True).stdout or open(db, "rb").read()
packs, gives = {}, {}
with tarfile.open(fileobj=io.BytesIO(raw)) as t:
    for m in t:
        if not m.name.endswith("/desc"): continue
        d = {k: v.split("\n") for k, v in re.findall(r"%(\w+)%\n(.*?)\n(?=\n|\Z)", t.extractfile(m).read().decode(), re.S)}; packs[d["NAME"][0]] = d
        for p in d.get("PROVIDES", []): gives.setdefault(re.split("[<>=]", p)[0], d["NAME"][0])
need, todo = {}, [PRE + w for w in want]
while todo:
    n = re.split("[<>=]", todo.pop())[0]; n = n if n in packs else gives.get(n) or sys.exit(f"no package gives {n}")
    if n not in need: need[n] = packs[n]; todo += packs[n].get("DEPENDS", [])
def fetch(d):
    name, want = d["FILENAME"][0], d["SHA256SUM"][0]; f = f"{cache}/{name}"
    if not os.path.exists(f): b = get(name); open(f + ".part", "wb").write(b); os.replace(f + ".part", f)
    if hashlib.sha256(open(f, "rb").read()).hexdigest() != want: os.remove(f); sys.exit(f"wrong checksum: {name}")
    return f
with concurrent.futures.ThreadPoolExecutor(6) as pool: files = list(pool.map(fetch, need.values()))
for f in files: subprocess.run(["tar", "--zstd", "-xf", f, "-C", target, "--exclude=.BUILDINFO", "--exclude=.MTREE", "--exclude=.INSTALL", "--exclude=.PKGINFO"], check=True)
with open(target + "/PACKAGES.txt", "w") as o:
    o.write("From https://repo.msys2.org/mingw/ucrt64 (sources: https://packages.msys2.org)\n"); o.writelines(f"{n[len(PRE):]} {d['VERSION'][0]}  {', '.join(d.get('LICENSE', []))}  {d.get('URL', [''])[0]}\n" for n, d in sorted(need.items()))
print(f"{len(files)} packages, {sum(map(os.path.getsize, files)) >> 20} MB, all checksums right")
