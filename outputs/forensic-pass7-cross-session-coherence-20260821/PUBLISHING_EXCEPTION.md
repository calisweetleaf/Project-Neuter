# Publishing Exception — Complete Five-Second Pair Audit

`coherence_pairs_5s.jsonl` is retained locally but intentionally omitted from
the GitHub source snapshot because its deterministic derived audit payload is
243.32 MB, exceeding GitHub's 100 MB per-file limit.

Nothing was deleted from the local casefile. The retained local run manifest
still records the complete output package. The summary distribution,
methodology, source hashes, tool, and all other Pass 7 artifacts are published.
The omitted audit payload can be regenerated from the private Pass 1 ledgers by
running:

```bash
python3 tools/pass7_cross_session_coherence.py \
  --root . \
  --run-id forensic-pass7-cross-session-coherence-20260821
```

This is a GitHub transport limit, not an evidentiary exclusion rule.
