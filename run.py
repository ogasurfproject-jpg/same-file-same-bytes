#!/usr/bin/env python3
"""Rebuild the eight August 2026 rings with both builders and write Table 1 and Table 2 of the paper from what came out.

Runs builders/python/make_ring.py and builders/node/make_ring.js, which are the files the paper names, unchanged.
Python 3.8 or later and Node.js 14 or later, standard libraries only, no network. A few seconds.
"""
import csv, hashlib, io, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "output"
ORDER = ["mcp", "hearing", "web", "gate", "jidec", "p001", "p002", "femtech"]     # the order of Table 1
SLUGS = [s + "-horizonshield-dev-mcp" for s in ORDER]


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def text(path):
    with io.open(path, encoding="utf-8", newline="") as f:
        return f.read()


def table(path, rows):
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def main():
    os.chdir(HERE)
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    node = shutil.which("node") or sys.exit("Node.js is needed for the second builder and was not found")

    # 1. The Python builder writes each ring from the history file. It is not shown the published ring.
    for slug in SLUGS:
        subprocess.run([sys.executable, "builders/python/make_ring.py", "--month", "2026-08",
                        "--history", "data/history/%s.json" % slug, "--out", OUT + "/rings_python"],
                       check=True, stdout=subprocess.DEVNULL)

    # 2. The Node.js builder rebuilds the rings in memory and prints the hash of the bytes it made beside the hash of
    #    the published file. It has no option to write them. What it printed is kept as it came.
    p = subprocess.run([node, "builders/node/make_ring.js", "data"], capture_output=True, text=True)
    with io.open(OUT + "/node_builder_log.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(p.stdout + p.stderr)
    by_node = dict(re.findall(r"^(\S+): claimed=\S+ rebuilt=([0-9a-f]{64}) ", p.stdout, re.M))

    # 3. The list of hashes that was stamped to Bitcoin (ledger entry 32).
    anchored = {}
    for line in text("data/rings/2026-08.sha256").splitlines():
        h, rel = line.split()
        anchored[rel.split("/")[1]] = h

    rows = [["endpoint", "sampled", "reached", "by_status", "manifest_hashes", "witnesses", "ring_sha256_prefix", "python", "node"]]
    full = [["endpoint", "anchored", "published_file", "python", "node"]]
    ok = 0
    for slug in SLUGS:
        path = OUT + "/rings_python/%s/2026-08.json" % slug
        ring = json.loads(text(path))
        a, f, y, n = anchored[slug], sha("data/rings/%s/2026-08.json" % slug), sha(path), by_node.get(slug, "")
        st = ring["instants_by_status"]
        rows.append([slug, ring["instants_sampled"], ring["instants_reached"],
                     ", ".join("%s %d" % (k, st[k]) for k in ("verified", "pending", "held") if k in st),
                     len(ring["manifest_hashes_observed"]), ring["witnesses"], a[:8],
                     "match" if y == a == f else "MISMATCH", "match" if n == a == f else "MISMATCH"])
        full.append([slug, a, f, y, n])
        ok += y == a == f and n == a
    table(OUT + "/table1.csv", rows)
    table(OUT + "/ring_hashes.csv", full)

    # Table 2: the identity of every artifact, computed from the files in this directory.
    t2 = [["artifact", "file", "sha256"],
          ["Specification", "data/spec/NENRIN_SPEC_v1.md"],
          ["Reference builder (Python)", "builders/python/make_ring.py"],
          ["Independent builder (Node.js)", "builders/node/make_ring.js"]]
    t2 += [["History export", "data/history/" + f] for f in sorted(os.listdir("data/history"))]
    t2 += [["Ring hashes, ledger entry 32", "data/ledger/entry_32.txt"],
           ["Result record, ledger entry 34", "data/ledger/entry_34.txt"],
           ["Correction record, ledger entry 36", "data/ledger/entry_36.txt"]]
    table(OUT + "/table2.csv", [t2[0]] + [r + [sha(r[1])] for r in t2[1:]])

    print("rings that both builders rebuilt byte for byte: %d of %d" % (ok, len(SLUGS)))
    same = True
    for name in ("table1.csv", "table2.csv"):
        eq = text(OUT + "/" + name) == text("expected/" + name)
        same = same and eq
        print("%s %s" % (name, "is the paper's table" if eq else "DIFFERS from expected/" + name))
    return 0 if ok == len(SLUGS) and same else 1


if __name__ == "__main__":
    sys.exit(main())
