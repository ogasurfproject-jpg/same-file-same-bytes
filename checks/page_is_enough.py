#!/usr/bin/env python3
"""A builder written from THIRD_BUILDER.md, to see that nothing is missing in that page. Do not read it before you have
written your own. It reads data/history/ and data/rings/2026-08.sha256, and no ring.

By the author of the first builder, who knew the rings: it tests the page and is not an independent implementation.
Then each rule of the page is left out or changed, and at least one ring must come out differently, or the rule is named
as one that these eight files do not test."""
import glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONE = ("one witness only, so no discrepancy could have been recorded this month; "
       "a single witness can be wrong and nobody was positioned to say so")
COUNTS = ("counts only; the ring never states a rate, a score or a rank, and any reader who "
          "computes one has left the record")
RECOMPUTE = ("python3 make_ring.py --verify <this file> --history <the /history export> [--prev <previous ring>]. "
             "Same bytes in, same sha256 out. Anyone can.")


def count(values):
    out = {}
    for v in values:
        out[v] = out.get(v, 0) + 1
    return out


def ring(doc, skip=""):
    entries, seen = [], set()
    for e in doc["entries"]:
        if e["at"].startswith("2026-08") or skip == "the month":
            if e["record_sha256"] in seen and skip != "one measurement once":
                continue
            seen.add(e["record_sha256"])
            entries.append(e)
    if skip != "the order":
        entries.sort(key=lambda e: (e["at"], e["record_sha256"]))
    if not entries:
        return None
    hashes, changes, before = [], [], None
    for e in entries:
        h = (e.get("surface") or {}).get("manifest_hash")
        if not h:
            if skip == "entries without a hash are passed over":
                before = None
            continue
        if h not in hashes:
            hashes.append(h)
        if before is not None and h != before:
            changes.append({"at": e["at"], "from": before, "to": h})
        before = h
    if skip == "hashes in the order they appear":
        hashes.sort()
    n = len(entries)
    k = sum(1 for e in entries if ((e.get("conditions") or {}).get("determinism") or {}).get("measured") is False)
    limits = [ONE] + (["determinism was not measured on %d of %d instants (no owner consent to call a tool); "
                       "unmeasured is not failed" % (k, n)] if k or skip == "the second sentence only when it applies" else []) + [COUNTS]
    reached = sum(1 for e in entries if (e["reachable"] is not False if skip == "null is not reached" else e["reachable"] is True))
    return {"schema": "nenrin-ring-v1", "ring": "2026-08", "endpoint": doc["endpoint"], "witnesses": 1,
            "witness_identities": [{"name": "gate.horizonshield.dev", "vantage": "cloudflare-worker"}],
            "instants_sampled": n, "instants_reached": reached,
            "instants_by_status": count(e["status"] for e in entries),
            "instants_by_consent_source": count(e.get("consent_source") or ("" if skip == "a missing source is none" else "none") for e in entries),
            "manifest_hashes_observed": hashes, "surface_changes": changes, "discrepancies": [],
            "first_instant": entries[0]["at"], "last_instant": entries[-1]["at"],
            "record_sha256_first": entries[0]["record_sha256"], "record_sha256_last": entries[-1]["record_sha256"],
            "prev_ring": None, "prev_ring_sha256": None, "limits": "; ".join(limits), "recompute": RECOMPUTE}


def hashes(skip=""):
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "history", "*.json"))):
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        r = ring(doc, skip)
        if r is None:
            continue
        text = json.dumps(r, sort_keys=skip != "members sorted at every level", indent=2, ensure_ascii=False) + ("" if skip == "the last line feed" else "\n")
        name = re.sub(r"[^a-z0-9]+", "-", doc["endpoint"].lower().replace("https://", "")).strip("-")
        out["rings/%s/2026-08.json" % name] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return out


def main():
    with open(os.path.join(ROOT, "data", "rings", "2026-08.sha256"), encoding="utf-8") as f:
        want = {name: h for h, name in (line.split() for line in f)}
    got = hashes()
    same = sum(got.get(k) == h for k, h in want.items())
    print("rings built from THIRD_BUILDER.md that have the hash of 2026-08.sha256: %d of %d" % (same, len(want)))
    for rule in ("the month", "the order", "one measurement once", "null is not reached", "a missing source is none",
                 "entries without a hash are passed over", "hashes in the order they appear",
                 "the second sentence only when it applies", "members sorted at every level", "the last line feed"):
        n = sum(hashes(rule).get(k) != h for k, h in want.items())
        print("without the rule '%s': %s" % (rule, "%d of %d differ" % (n, len(want)) if n else "none differs, so these files do not test it"))
    return 0 if got == want else 1


if __name__ == "__main__":
    sys.exit(main())
