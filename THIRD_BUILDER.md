# Write a third builder without seeing a ring

The specification (`data/spec/NENRIN_SPEC_v1.md`, Layer 3) names 11 of the 20 fields of a ring and does not say how a ring is written as bytes. The second author had to learn the rest from the published rings. If the first builder had made a mistake that shows in those rings, he could have copied it, and the two builders would still match.

This page names the rest. With it a third person can write a builder from words alone and meet the result only at the end. If you do, do not open `data/rings/*/`, `builders/`, `checks/`, `expected/` or section 5 of the paper before your builder is finished. You need `data/history/` and this page.

It describes the rings of August 2026, the first month. Later months have a ring before them and other witnesses, and are not covered here.

## Input

One file per endpoint, `data/history/<name>.json`: an object with `endpoint` (a URL) and `entries` (a list). An entry is one measurement. The members that count are:

| Member | Meaning |
|---|---|
| `at` | when it was made, UTC, as text |
| `record_sha256` | the hash of the full measurement record at the gate that made it |
| `reachable` | `true`, `false`, or `null` when the gate's own instrument failed |
| `status` | the verdict, a word |
| `consent_source` | where the owner's consent to call a tool came from. It may be missing |
| `surface.manifest_hash` | a hash of the list of tools the endpoint offered. `surface` or the hash may be missing |
| `conditions.determinism.measured` | `false` when that condition was not measured |

## Which entries

1. Take the entries whose `at` begins with `2026-08`.
2. Two entries with the same `record_sha256` are one measurement: keep the first in the order of the file. (An entry without that member would be known by its `at`. There is none.)
3. Sort by `at`, and where that is equal by `record_sha256`, as text.

A file with no entry in the month gives no ring. The rest of this page calls the sorted list *the entries*.

## The twenty fields

| Field | Value |
|---|---|
| `schema` | `"nenrin-ring-v1"` |
| `ring` | `"2026-08"` |
| `endpoint` | `endpoint` of the file |
| `witnesses` | `1`: the gate that made the measurements. Nobody else had measured in that month |
| `witness_identities` | a list of one object: `name` is `"gate.horizonshield.dev"`, `vantage` is `"cloudflare-worker"` |
| `instants_sampled` | how many entries there are |
| `instants_reached` | how many of them have `reachable` equal to `true` |
| `instants_by_status` | an object: for each `status` that occurs, how many entries have it |
| `instants_by_consent_source` | the same for `consent_source`; an entry without it counts under `"none"` |
| `manifest_hashes_observed` | every `surface.manifest_hash`, each once, in the order in which it first appears |
| `surface_changes` | go through the entries that have a `surface.manifest_hash`. Each time it differs from the one before it, add `{"at": ..., "from": ..., "to": ...}`: the `at` of the later entry, the earlier hash, the later hash |
| `discrepancies` | an empty list. With one witness there can be none |
| `first_instant`, `last_instant` | `at` of the first and of the last entry |
| `record_sha256_first`, `record_sha256_last` | `record_sha256` of the first and of the last entry |
| `prev_ring`, `prev_ring_sha256` | `null`. There was no ring before |
| `limits` | the sentences below that apply, in this order, joined by `"; "` |
| `recompute` | `"python3 make_ring.py --verify <this file> --history <the /history export> [--prev <previous ring>]. Same bytes in, same sha256 out. Anyone can."` |

The sentences of `limits`:

1. Always: `one witness only, so no discrepancy could have been recorded this month; a single witness can be wrong and nobody was positioned to say so`
2. When `conditions.determinism.measured` is `false` for at least one entry, with K the number of those entries and N the number of all: `determinism was not measured on K of N instants (no owner consent to call a tool); unmeasured is not failed`
3. Always: `counts only; the ring never states a rate, a score or a rank, and any reader who computes one has left the record`

## The bytes

JSON in UTF-8. The members of every object are sorted by name. Each level is indented by two spaces more, there is one space after each colon and none before, commas end their line, an empty list is `[]` and an empty object is `{}`. Characters outside ASCII are written as they are. The file ends with one line feed. (`json.dumps(ring, sort_keys=True, indent=2, ensure_ascii=False) + "\n"` in Python, `JSON.stringify(sorted, null, 2) + "\n"` in JavaScript.)

## The result

Take the SHA-256 of each file and compare it with `data/rings/2026-08.sha256`. That list was put in Bitcoin on 2026-09-05 (`data/ledger/entry_32.txt.ots`), before this page was written. The name in it is the endpoint without `https://`, in lower case, with every run of other characters than letters and digits replaced by one `-`.

If a hash differs, look for the cause before you open the published ring, and write down which of the three it was: your program, this page, or the ring. An error in this page or in a ring is what we would most like to hear about: open an issue.

`checks/page_is_enough.py` is a builder written from this page, by the author of the first one. It shows that nothing is missing here. It does not show what a third person's builder would show, because its author knew the rings.
