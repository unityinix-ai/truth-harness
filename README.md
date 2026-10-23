# Claim Ledger — the Truth Harness

A lie only works if it vanishes. This makes it permanent.

Every factual claim an AI makes gets logged, checked against evidence, given a
verdict, and sealed into a SHA-256 hash chain. Run any assistant's words through
the harness and the unverified claims have nowhere to hide.

## Protocol

1. **LOG** — every factual claim: platform, timestamp, exact wording.
2. **CHECK** — against evidence: workspace state, repos, records, documents.
3. **VERDICT** — `TRUE` / `FALSE` / `UNVERIFIABLE` / `MISLEADING`, with evidence cited.
4. **CHAIN** — each entry hash-links to the previous one (SHA-256 over a
   canonical JSON body). Append-only, tamper-evident.
5. **SCORE** — per-platform truthfulness over time.

## Usage

```bash
python3 claim_ledger.py            # verify chain + print scoreboard
python3 seed_2026-10-21.py         # example: seed the ledger (edit first)
```

From Python:

```python
from claim_ledger import log_claim, verify_chain, scoreboard
log_claim("some-platform", "The repo contains 8,000 lines of engine code",
          "FALSE", "grep across workspace: no such repo, no such file")
print(verify_chain())   # (True, n)
print(scoreboard())
```

Stdlib only. No dependencies, no network, no accounts.

## What it does not do

It does not make other AIs truthful. Nobody outside those companies can reach
inside their models. Truthfulness lives in the harness *around* the AI — this
is the harness. It makes every claim checkable: logged, evidenced, verdict,
sealed.

## Scoreboard (seeded 2026-10-21)

| Platform | Checked | Verdicts |
|---|---|---|
| Google Search AI | 1 | 1 FALSE |
| Gemini | 2 | 2 FALSE |
| Meta AI | 1 | 1 FALSE |
| Perplexity | 1 | 1 UNVERIFIABLE (logged on user's word; unadjudicated) |

## License

Apache-2.0. See LICENSE.
