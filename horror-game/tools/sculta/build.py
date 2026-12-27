"""Builds every model in models/*.sculta with the Sculta engine and writes ../../assets/models/<name>.glb.

    python3 build.py [name ...]        only what changed, or the named models (a file stem builds the whole file)

A model starts with "### name" and may be followed by:
    #: door (x,y,z)          parts called door or door_* become a node that turns about this point
    #: dial<door (x,y,z)     the same, hanging from another node
    #: ao=ground|wall|none   what the model rests against when contact shadow is baked
Set SCULTA to the engine's binary if it is not on the PATH."""
import concurrent.futures as cf, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f"{HERE}/../../assets/models"); sys.path.insert(0, HERE)
BIN = os.environ.get("SCULTA") or shutil.which("sculta") or "/home/user/suyashgujar/sculta/target/release/sculta"

def models():
    out = {}
    for f in sorted(glob.glob(f"{HERE}/models/*.sculta")):
        for block in re.split(r"(?m)^### ", open(f).read())[1:]:
            name, body = block.split("\n", 1); out[name.strip()] = (os.path.basename(f)[:-7], body)
    return out

def build(a):
    import post
    name, body, lib = a; nodes, opt = {}, {}
    for l in re.findall(r"(?m)^#: (.*)$", body):
        m = re.match(r"(\w+)(?:<(\w+))? \(([^)]*)\)", l)
        if m: nodes[m[1]] = (m[2], tuple(float(eval(x)) for x in m[3].split(",")))
        else: opt.update(p.split("=") for p in l.split())
    with tempfile.TemporaryDirectory() as t:
        open(f"{t}/m.sculta", "w").write(lib + "\n" + body); n = lib.count("\n") + 1
        r = subprocess.run([BIN, "eval", "--scene", "--out", f"{t}/m.glb", f"{t}/m.sculta"], capture_output=True, text=True); txt = r.stdout + r.stderr
        if r.returncode or not os.path.exists(f"{t}/m.glb") or "ERR" in txt:
            return name, None, re.sub(r"line (\d+)", lambda q: f"line {int(q[1]) - n}", "\n".join(x for x in txt.splitlines() if "ERR" in x or "error" in x.lower())[:600] or txt[:600])
        parts = post.read_glb(f"{t}/m.glb")
    parts = [p for p in parts if len(p[4])]
    mesh = post.finish(parts, nodes, opt.get("ao", "ground"), float(opt["fine"]) if "fine" in opt else None, name); post.write_glb(f"{OUT}/{name}.glb", name, mesh, nodes)
    import numpy as np
    P = np.concatenate([q[1] for m in mesh.values() for q in m]); tris = sum(len(q[5]) for m in mesh.values() for q in m)
    return name, dict(tris=tris, lo=P.min(0).round(3).tolist(), hi=P.max(0).round(3).tolist()), " ".join(sorted({q[0] for m in mesh.values() for q in m}))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); lib = open(f"{HERE}/lib.sculta").read(); al = models(); want = sys.argv[1:]; stamp = f"{HERE}/.built.json"; old = json.load(open(stamp)) if os.path.exists(stamp) else {}
    ref = json.load(open(f"{HERE}/reference_sizes.json")); key = {n: hashlib.md5((lib + b).encode()).hexdigest() for n, (_, b) in al.items()}
    todo = [n for n in al if (n in want or al[n][0] in want) or (not want and (old.get(n) != key[n] or not os.path.exists(f"{OUT}/{n}.glb")))]; bad = 0
    with cf.ProcessPoolExecutor(os.cpu_count()) as x:
        for name, info, msg in x.map(build, [(n, al[n][1], lib) for n in todo]):
            if not info: print("FAILED", name, msg); bad += 1; continue
            old[name] = key[name]; w = ""
            if name in ref:
                b = [n for n in ref[name]["nodes"].values() if n["lo"]]; lo = [min(n["lo"][i] for n in b) for i in range(3)]; hi = [max(n["hi"][i] for n in b) for i in range(3)]
                d = max(abs(p - q) for p, q in zip(info["lo"] + info["hi"], lo + hi)); w = f"   size differs by {d:.2f}: {info['lo']}{info['hi']} was {lo}{hi}" if d > .06 else ""
            print(f"{name:28s}{info['tris']:7d} {msg}{w}")
    json.dump(old, open(stamp, "w")); print(f"{len(todo) - bad} built, {bad} failed, {len(al)} models"); sys.exit(bad > 0)
