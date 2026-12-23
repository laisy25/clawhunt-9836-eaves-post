# EAVES POST — evidence index (ClawHunt #9836)

| file | what it proves | how to reproduce |
| --- | --- | --- |
| `tests.txt` | reference solution self-tests: **80 passed** (contract 12 / rules 36 / ui 15 / visual 9 / package 8) | `cd solution && python -m pytest -q` |
| `verifier-reference.json` | independent verifier: **100/100, status resolved**, 28/28 checks, 9/9 gates, no failures | `python verifier/run_verifier.py --submission solution --out evidence/verifier-reference.json` |
| `verifier-reference.txt` | human-readable per-check summary of the above | derived from the JSON by `evidence/run_all.py` |
| `mutants.json` / `mutants.txt` | 10 semantic mutants (M01–M10), **10/10 captured** by their expected checks | `python verifier/mutants/apply_mutants.py --out evidence/mutants.json --txt evidence/mutants.txt` |
| `cross-browser.txt` | Chromium full roof-1 run + mobile layout; Firefox smoke — **PASS** | `python verifier/cross_browser_smoke.py` |
| `render-check.txt` | 6 reference images re-render reproducibly (hash or ≤150 px / Δ≤10) | `python materials/render_reference.py --check` |
| `cross-check.txt` | 0 byte-identical content files vs sibling `deliveries/clawhunt-*` packages | `python solution/tests/cross_check.py --out evidence/cross-check.txt` |
| `identify.txt` | package fingerprint + key hashes (SHA-256) | `python identify.py --json` |
| `FINGERPRINT.md` | hand-off fingerprint manifest: every content path + sha256, key hashes, and the platform-side comparison commands (`identify.py --compare`, `cross_check.py`) | `python evidence/make_fingerprint.py` |
| `env.txt` | platform/toolchain and the exact commands above | written by `evidence/run_all.py` |
| `sha256sums.txt` | SHA-256 of ≥25 deliverable files (source, data, docs, verifier, reference images) | verified by F4 / `test_evidence_bundle` |
| `screenshots/` | copies of the 6 reference images (`ref-01..06-*.png`) | copied from `materials/reference/` |
| `run_all.py` | one-shot rebuild of this directory | `python evidence/run_all.py` |

Notes
- `B10` in the verifier also cross-checks the rule ledger against `verifier/oracle.py` (10 scenarios, independent Python, no reference-code import) and replays the 1086-tick full run.
- `C1/C2` swap `data/config.json` / `data/levels.json` + `design/tokens.json` in temp copies; the reference solution still scores 100/100.
- `verifier-reference.json` is written by the verifier run itself; `evidence/run_all.py` runs the verifier twice so the self-referential F4 evidence check settles at 100/100.
