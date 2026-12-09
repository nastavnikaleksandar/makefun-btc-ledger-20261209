# Experiment Report

## Candidate and experiment measurements

The experiment results below were supplied for the separate local candidates:

| Candidate | Score (BTC) | Trades | Notes |
|---|---:|---:|---|
| Initial | 0.978181 | 21 | 12 rejected orders |
| Rotating | 0.758608 | 59 | Higher churn |
| One-shot 4-bar relative momentum | 1.071400 | 1 | One ETH buy; no rejected orders |
| ETH buy-and-hold reference | 1.068868 | — | Reference |

These are not results of an official grader run against this repository version.
The 1.071400 score belongs to the separate experimental candidate and is not
claimed here as verified.

## Repository reproduction

`main.py` now independently implements the supplied one-shot specification:
timestamp-batched rankings using four completed closes, one positive-signal
100% entry, a 20% least-negative fallback after 32 timestamps, one global
exact-next-candle order, and an 8% trailing stop with no re-entry. Tests cover
those rules, malformed input, protocol output, and repeat-run determinism.

## Validation and limitations

The Python unit-test command was attempted, but process launch was blocked by
the sandbox's Bubblewrap/slirp4netns setup. No test pass or repository score is
claimed. The official grader was not run in this session, as requested. The
candidate should be graded outside this sandbox before any performance claim;
the practice window is short and does not predict the final market.


## Final verified status — 2026-12-09

The final implementation and test suite were re-authored by GitHub Copilot
Fusion in the recorded Copilot CLI session. ChatGPT then performed tests and
grading only; it did not edit the source after that re-authoring.

Validation:
- Python 3.13.18: 9/9 unit tests passed.
- Official Make.fun local check: ok=true; no failed local/transcript checks.
- Transcript reproduction at the initial final-grade run: 351/424 counted lines = 82.7830188% authored,
  above the required 30%; 0 pasted lines. The post-publication pre-submit check,
  with the expanded report included in the snapshot, counted 351/455 lines = 77.1%;
  still above the required 30%, with 0 pasted lines.
- Usage/cost: 30 records, 30 priced, 0 unpriced, 0 partial; computed model
  cost $0.045913. Two records trigger inconsistent_usage_lines, so
  efficiency_eligible=false. Do not alter the original transcript to hide this.
- Official local grader with transcript bundle: valid=true,
  prize_eligible=true, ranked=true, L1 reproduced=true.
- Score: 1,071,400,244,780 pBTC (1.071400244780 BTC).
- Final balance: 1,091,151,942,431 pBTC (1.091151942431 BTC).
- Worst drawdown: 18,101 ppm; trades: 1; rejected: 0.
- Action log SHA256: 07088a99ea789d8362d2c2c9b5653011e98beca474bb1fb15bdce4b3983d2e8c.
- Grade result SHA256 with transcript bundle:
  bbc4dbabc0722f79067e50d2e626fca711ee027e7da7bfe28945ee2f575df9b7.
- Evidence bundle SHA256:
  9d70bf7b3d96acffad71a83ff76f5e0370be3ff1ba58596df18e32588dcacfac.

Publication update (2026-12-09): the verified source and tests were published
to the public GitHub repository
https://github.com/nastavnikaleksandar/makefun-btc-ledger-20261209
under the authenticated GitHub login nastavnikaleksandar. Seven published
files were fetched back and matched byte-for-byte with the local verified
workspace. The repository was created after the competition opened. The
site-side checks for ownership, repository age, pushed commit and duplicate
entry remain authoritative at submission and are not represented here as
server-confirmed. No Make.fun submission, wallet initialization, signature,
wallet operation, funding or transaction was performed. Entry deadline:
2026-12-11 12:00 UTC.

The local process grader runs unisolated on this host and has no image digest;
the server-side intake and grading checks remain authoritative.
