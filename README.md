# Same File In, Same Bytes Out: the computations of the paper

Code and data for

> Toshikatsu Oga and Federico Blanco Sánchez-Llanos, *Same File In, Same Bytes Out: Reproducible Conduct Records for Agent-Facing Services, Tested by an Independent Reimplementation*, working paper v0.3, 2026-09-06, SSRN 7419998, <https://ssrn.com/abstract=7419998>, CC BY 4.0. A copy is in `paper/`.

The paper says that two programs, written by two people in two languages, turn the same eight input files into the same eight output files, byte for byte. This directory holds the eight files, both programs and one command, so that a third person can see whether that is so.

## Run it

You need Python 3.8 or later and Node.js 14 or later. Nothing is installed, nothing is fetched, no account is needed. It takes a few seconds and little memory.

    python3 run.py

or `make`. It should end with

    rings that both builders rebuilt byte for byte: 8 of 8
    table1.csv is the paper's table
    table2.csv is the paper's table

The exit code is 0 only then. `output/` is made new on every run.

## What goes in

| Path | What it is |
|---|---|
| `data/history/*.json` | Nine files of dated measurements, as committed on 2026-09-05 in [mcp-conduct-register](https://github.com/ogasurfproject-jpg/mcp-conduct-register) (commit `65ad551`). Eight of them give a ring; the ninth had no measurement in August and is listed in Table 2 |
| `data/rings/` | The eight published rings, and `2026-08.sha256`, the list of their hashes |
| `data/ledger/entry_32.txt`, `_34`, `_36` | The three records the paper cites, as bytes: the list of ring hashes, the result, and the correction. **Read 34 together with 36**: entry 34 says that the second builder was written "from the spec alone", and entry 36 corrects that. The `.ots` files are their OpenTimestamps proofs (optional: `ots verify`, needs the OpenTimestamps client and a Bitcoin node or a block explorer) |
| `data/spec/NENRIN_SPEC_v1.md` | The specification both programs cite |
| `builders/python/make_ring.py` | The reference builder, by T. Oga. The file the paper names, sha256 `69719fed...` |
| `builders/node/make_ring.js` | The independent builder, by F. Blanco Sánchez-Llanos, from [invinoveritas](https://github.com/babyblueviper1/invinoveritas) commit `917dd97`. The file the paper names, sha256 `5167188a...` |
| `expected/` | Tables 1 and 2, copied from the text of the paper and of ledger entry 34, not from a run |

## What comes out

| Path | Where it is in the paper |
|---|---|
| `output/table1.csv` | Table 1, section 5.1: the counts of the eight rings, and whether each builder made the same bytes |
| `output/table2.csv` | Table 2, section 5.2: the sha256 of every artifact |
| `output/ring_hashes.csv` | The full hashes behind Table 1: the anchored one, the published file, and what each builder made |
| `output/rings_python/*/2026-08.json` | The rings as the Python builder wrote them |
| `output/node_builder_log.txt` | What the Node.js builder printed. It compares in memory and has no option to write its rings |

## Check it without our script

    python3 builders/python/make_ring.py --month 2026-08 --history data/history/gate-horizonshield-dev-mcp.json --out /tmp/rings
    cmp /tmp/rings/gate-horizonshield-dev-mcp/2026-08.json data/rings/gate-horizonshield-dev-mcp/2026-08.json
    node builders/node/make_ring.js data

To see that a difference is seen, change one digit in a file under `data/history/` and run it again.

## Who has run it

> "On 29 December 2026 Federico Blanco Sánchez-Llanos (invinoveritas) ran it from a clean copy, without network, on Python 3.12 and Node 22: 8 of 8 rings, and both tables match the paper. Beyond the command, he checked that the nine history files are the ones in the register at 65ad551, that make_ring.js is his file from 917dd97, and that the expected tables match the PDF. One changed digit in the gate's history turns the run red. With the published gate ring changed instead, both builders still made the original hash."

These are his words. He wrote one of the two builders, so this is a check by a co-author, not an independent one.

Nobody without a part in the paper has told us of a run yet. If you run it, an issue with what you saw is welcome, also when something does not match.

## What this shows, and what it does not

- A match shows that the ring is a fixed function of its input file. It does not show that the measurements in that file are true. The paper says so in section 7.
- The input files were made and committed by the first author, who also runs the service that measured them.
- The two builders were written by two people who knew each other's work. The second one had run the first builder as a black box and had read the published rings before writing his own. That he had not read the body of the first builder is his own statement, and nobody can check it (section 4.2).
- A match does not show that both programs are right. The specification names 11 of a ring's 20 fields. The second author learned the other nine from the published rings. If the first builder had made a mistake that shows in those rings, he could have copied it, and the two would still match.
- Sections 1 to 4 and 6 to 9 of the paper hold no other number that comes from a computation in this directory. Table 3 is a comparison of the two programs made by reading them.

## Write a third builder without seeing a ring

The last point can be closed, but only by somebody else. [`THIRD_BUILDER.md`](THIRD_BUILDER.md) names all twenty fields and the bytes in words, so that a builder can be written without a look at a ring or at either program. The hashes it has to meet were put in Bitcoin on 2026-09-05. The page was written afterwards and is not part of the paper.

    python3 checks/page_is_enough.py

builds the eight rings from that page and compares the hashes. It shows that nothing is missing in the page. It is by the first author and shows no more than that.

## Later months

Section 8 of the paper announced a test with the September 2026 rings. Those rings were made late, on 2026-12-29, and the witness path did show faults in the Python builder. They are described, with the later rings, in the [register's README](https://github.com/ogasurfproject-jpg/mcp-conduct-register#rings). The second author has since written a builder that covers those months. He wrote it while reading the Python one, so it answers another question than the paper does. None of this is part of the paper or of this directory.

## Licences

`run.py`, `builders/python/` and the data: MIT (`LICENSE`). `builders/node/`: Apache License 2.0 (`builders/node/LICENSE`). The paper: CC BY 4.0.
