# Round 3 — native EMK observer-intervention recognition

This round resumes the earlier [SETU v2 EMK-1 path-verification design](https://github.com/Monty-Dabas/Publications/blob/2eadebb1a35435f362e7f1a56b9fbe5a40b234b4/setu/mobile/EMK.md).
The [NOI-1/2 written proof](https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems/blob/b6fa6c1ae703aea3b1cb498f0b7bc886b0e932a7/NATIVE_OBSERVER_INTERVENTION.md)
establishes exact detection of changed admitted transport operators using retained relative prefix seam memory, with verdict invariance under a common invertible change of reference.

## Reproduce

From the red-team repository root, using Python 3.12:

```sh
git clone https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems.git crypto-review
git -C crypto-review fetch origin research/emk-seam-path-pq-v2-2027-01-01
git -C crypto-review checkout --detach b6fa6c1ae703aea3b1cb498f0b7bc886b0e932a7
python3.12 -B curvature_crypto/replay_observer.py --crypto-checkout crypto-review --verify curvature_crypto/RESULT_OBSERVER.json
python3.12 -OB curvature_crypto/replay_observer.py --crypto-checkout crypto-review --verify curvature_crypto/RESULT_OBSERVER.json
```

A local source-file replay in both Python modes used a separately implemented exact 2x2 matrix representation as the oracle. This is not an external audit, a full fresh-clone test, a CI result or a quantum-hardware experiment.

| Test | Observed |
|---|---:|
| Full-prefix matrix-oracle comparisons | 256 |
| Unchanged histories accepted | 256 |
| One-step operator substitutions held | 3,072 |
| Changed histories returning to same endpoint held | 256 |
| Common reference-change verdicts preserved | 512 |
| Event-schedule mismatch | held |

[Recorded results](RESULT_OBSERVER.json).

## Boundary

The exact theorem is independent of the computational power of an adversary choosing an admitted changed path, provided the expected reference and actual observations are trusted and all declared prefixes are retained. It is not a standalone encryption or post-quantum signature hardness proof, nor does it establish that every passive physical observer causes measurable curvature change. A false or incomplete registration can escape a comparison of supplied inputs. Prior standard ML-DSA-65 reduction and the v1/v2 results remain distinct. No financial or production-security conclusion is inferred.
