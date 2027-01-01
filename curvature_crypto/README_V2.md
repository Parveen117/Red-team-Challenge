# Round 2 — exact EMK seam memory + ML-DSA-65

The v1 counterexample and results remain unchanged. This round targets the
separate [experimental crypto candidate at 9163211](https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems/blob/916321170d55abe014209d0bef726afa46b44db0/README_SEAM_PATH_V2.md)
([PR #4](https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems/pull/4)).
SMP-1 is a written injectivity proof for the finite lifted path carrier.
SMP-2 is a written conditional quantum unforgeability reduction to standard
ML-DSA-65 with classical signing queries. No new geometry-derived quantum
hardness assumption or unconditional unbreakability is claimed.

The exact signed transcript retains initial phase/sheet, initial tangent,
ordered unwrapped signed turns and ordered connection increments. It is
reconstructible, with explicit context and payload anchor. A visible
curvature/holonomy summary alone remains non-injective.

## Reproduce

Use the pinned candidate source, a trusted isolated environment, Python 3.12
and a backend supporting ML-DSA-65 (cryptography 50.0.0 used locally).

```sh
git clone https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems.git crypto-v2-review
git -C crypto-v2-review fetch origin research/emk-seam-path-pq-v2-2027-01-01
git -C crypto-v2-review checkout --detach 916321170d55abe014209d0bef726afa46b44db0
python3.12 -B curvature_crypto/replay_v2.py --crypto-checkout crypto-v2-review --verify curvature_crypto/RESULT_V2.json
python3.12 -OB curvature_crypto/replay_v2.py --crypto-checkout crypto-v2-review --verify curvature_crypto/RESULT_V2.json
```

Replay pins all imported crypto repository modules, runs exact finite
roundtrips and generates fresh ephemeral ML-DSA-65 keys; outputs are counts,
not key material or nondeterministic signatures. The local author-side
source-file run (not a full clone or independent lab replay) matched in both
Python modes.

| Test | Observed |
|---|---:|
| Exhaustive admitted paths in declared small fixture | 10,140 |
| Exact full-record aliases | 0 |
| Prior and additional targeted path pairs distinguished | 4/4 |
| Additional equal-visible-summary controls | 2 |
| Genuine ML-DSA-65 signatures accepted | 32/32 |
| Changed paths, changed connections, wrong key, altered signature, changed context, noncanonical record, edited derived summary | 32/32 rejected per category (224 total) |

[Recorded results](RESULT_V2.json). The original v1 result remains valid
for the old summary; v2 resolves the declared path identity problem by
retaining more information, not by making the old summary injective.

## Remaining attack obligations

- Try to produce a distinct admitted path with identical canonical bytes;
  this would contradict SMP-1. Different unobserved continuous trajectories
  with identical supplied ticks are outside the finite theorem.
- Try to forge a new canonical signed transcript without the private key
  under the declared classical-query quantum adversary experiment; this
  would contradict the conditional reduction assumptions or reveal an
  implementation fault. An independent ML-DSA-65 hardness proof is not supplied.
- An identical previously signed record still verifies. Replay prevention
  requires external nonce/sequence state or policy and is deliberately not
  claimed here. No confidentiality, actual quantum-hardware cryptanalysis,
  side-channel audit, authentic key distribution or live financial authorization
  is demonstrated.

All activity is confined to the public synthetic harness. Use the actual
crypto repository security policy for private, security-sensitive findings.
