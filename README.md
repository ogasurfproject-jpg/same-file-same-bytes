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
| `data/ledger/entry_32.txt`, `_34`, `_36` | The three records the paper cites, as bytes: the list of ring hashes, the result, and the correction. The `.ots` files are their OpenTimestamps proofs (optional: `ots verify`, needs the OpenTimestamps client and a Bitcoin node or a block explorer) |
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

## What this shows, and what it does not

- A match shows that the ring is a fixed function of its input file. It does not show that the measurements in that file are true. The paper says so in section 7.
- The input files were made and committed by the first author, who also runs the service that measured them.
- The two builders were written by two people who knew each other's work. The second one had run the first builder as a black box and had read the published rings before writing his own (section 4.2).
- Sections 1 to 4 and 6 to 9 of the paper hold no other number that comes from a computation in this directory. Table 3 is a comparison of the two programs made by reading them.

## Later months

Section 8 of the paper announced a test with the September 2026 rings. Those rings were made late, on 2026-12-29, and the witness path did show faults in the Python builder. They are described, with the later rings, in the [register's README](https://github.com/ogasurfproject-jpg/mcp-conduct-register#rings). The second author has since written a builder that covers those months. He wrote it while reading the Python one, so it answers another question than the paper does. None of this is part of the paper or of this directory.

## Licences

`run.py`, `builders/python/` and the data: MIT (`LICENSE`). `builders/node/`: Apache License 2.0 (`builders/node/LICENSE`). The paper: CC BY 4.0.
