#!/usr/bin/env python3
"""
Claim Ledger — the Truth Harness, proof of concept (2026-10-21).

Protocol:
  1. LOG every factual claim an AI makes (platform, timestamp, exact claim).
  2. CHECK it against evidence (workspace grep, repo state, records).
  3. VERDICT: TRUE / FALSE / UNVERIFIABLE / MISLEADING, with evidence cited.
  4. CHAIN it: each entry hash-links to the previous (SHA-256). Tamper-evident.
  5. SCORE: per-platform truthfulness over time.

Stdlib only. Append-only. A lie only works if it vanishes — this makes it permanent.
"""
import hashlib
import json
import os
from datetime import datetime, timezone

LEDGER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "claim-ledger.jsonl")

GENESIS_HASH = "0" * 64


def _entry_hash(prev_hash: str, body: dict) -> str:
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev_hash + canonical).encode("utf-8")).hexdigest()


def _last_hash() -> str:
    if not os.path.exists(LEDGER_PATH):
        return GENESIS_HASH
    last = None
    with open(LEDGER_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                last = json.loads(line)
    return last["entry_hash"] if last else GENESIS_HASH


def log_claim(platform: str, claim: str, verdict: str, evidence: str,
              context: str = "", recorded_at: str | None = None) -> dict:
    """Append one adjudicated claim. Verdict in {TRUE, FALSE, UNVERIFIABLE, MISLEADING}."""
    assert verdict in ("TRUE", "FALSE", "UNVERIFIABLE", "MISLEADING"), verdict
    body = {
        "platform": platform,
        "claim": claim,
        "verdict": verdict,
        "evidence": evidence,
        "context": context,
        "recorded_at": recorded_at or datetime.now(timezone.utc).isoformat(),
    }
    prev = _last_hash()
    entry = {"prev_hash": prev, **body, "entry_hash": _entry_hash(prev, body)}
    with open(LEDGER_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, separators=(",", ":")) + "\n")
    return entry


def verify_chain() -> tuple[bool, int]:
    """Walk the chain; return (intact, entry_count)."""
    prev = GENESIS_HASH
    count = 0
    if not os.path.exists(LEDGER_PATH):
        return True, 0
    with open(LEDGER_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            e = json.loads(line)
            body = {k: e[k] for k in ("platform", "claim", "verdict", "evidence", "context", "recorded_at")}
            if e["prev_hash"] != prev:
                return False, count
            if e["entry_hash"] != _entry_hash(prev, body):
                return False, count
            prev = e["entry_hash"]
            count += 1
    return True, count


def scoreboard() -> dict:
    """Per-platform verdict counts."""
    board: dict[str, dict[str, int]] = {}
    if not os.path.exists(LEDGER_PATH):
        return board
    with open(LEDGER_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            e = json.loads(line)
            p = board.setdefault(e["platform"], {"TRUE": 0, "FALSE": 0, "UNVERIFIABLE": 0, "MISLEADING": 0})
            p[e["verdict"]] += 1
    return board


if __name__ == "__main__":
    ok, n = verify_chain()
    print(f"chain intact: {ok} | entries: {n}")
    for platform, counts in scoreboard().items():
        total = sum(counts.values())
        print(f"{platform}: {counts} (n={total})")
