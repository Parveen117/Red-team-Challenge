# Curvature-Safe Cryptography — quantum-resistance red-team challenge

**Challenge hypothesis, not established claim:** can curvature-based recognition
add independently verified path integrity to standard authentication, and can
that composed design support a rigorously specified quantum-resistant protocol?
"Unbreakable cryptography" is a research question, not the current result.

## Target and boundaries

The target is the public experimental [Curvature-Safe Cryptography implementation](https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems/blob/efb9284e0d153a04d2824761949d5c43c5e77bc8/README_CURVATURE_SAFE_CRYPTO.md).
It binds a recognition certificate with SHA-256 and HMAC-SHA256; the curvature,
phase and holonomy metrics are a recognition layer, not a standalone encryption,
signature or key-establishment primitive. HMAC verifiers share the secret.
The current code does not establish a proof of new quantum hardness. A future
post-quantum signature adapter can be separately tested against standards such as
[NIST FIPS 204 ML-DSA](https://csrc.nist.gov/pubs/fips/204/final).
No change to living wallets, assets, networks, or established cryptography is proposed.

## Reproduce the first red-team run

Clone the public crypto repository into a separate review directory and use
the exact target revision. Use synthetic data only; no live network, wallet,
production secret or third-party service. The harness checks the source-byte
pins of the four imported modules before execution.

```sh
git clone https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems.git crypto-review
git -C crypto-review checkout --detach efb9284e0d153a04d2824761949d5c43c5e77bc8
python3.12 -B curvature_crypto/replay.py --crypto-checkout crypto-review --verify curvature_crypto/RESULT.json
python3.12 -OB curvature_crypto/replay.py --crypto-checkout crypto-review --verify curvature_crypto/RESULT.json
```

The author-side run used the pinned source files fetched directly from GitHub,
not a full checkout. The harness uses only the standard library. The original
pytest test suite was not run in this environment because pytest was unavailable.
The recorded output is [RESULT.json](RESULT.json).

| Test | Observed result |
|---|---|
| Correctly authenticated synthetic certificates | 32/32 accepted |
| Unsigned metric edit | 32/32 rejected |
| Different synthetic key | 32/32 rejected |
| Changed rotation turn / holonomy | 2/2 diagnostic controls detected |
| Distinct synthetic paths with equal summaries | Counterexample observed; both legitimately issued certificates verify |

The last row is important: the public rotation-curvature and holonomy summaries
are not injective encodings of arbitrary paths. A geometric summary match alone
does not prove raw path identity. This is separate from an unauthorized
certificate forgery; the test did not forge a full-strength HMAC.

## Quantum model: deliberately tiny public fixtures

The replay classically enumerates a 4-, 6- or 8-bit synthetic HMAC key space
to construct an ideal marked-state oracle, then simulates Grover amplitude
evolution. This is not execution of a reversible SHA-256 circuit, not a quantum
hardware run, and not an estimate of the cost of a full-strength attack.

| Toy key bits | Ideal oracle rounds | Simulated success probability |
|---:|---:|---:|
| 4 | 3 | 0.961318969727 |
| 6 | 6 | 0.996585680787 |
| 8 | 12 | 0.999947042103 |

The toy results illustrate why a quantum threat model must account for key
entropy, oracle cost, attack resources and the authentication primitive. They
neither break a real key nor prove full-strength quantum resistance.

## What qualifies as a result

- **Recognition counterexample:** identify different admitted paths with the
  same published readout, or demonstrate a missed required distinction. State
  the equivalence contract; an intended equivalence is not itself an attack.
- **Authentication failure:** with no signing secret and within an explicitly
  stated offline adversary model, produce an unauthorized accepted certificate.
  A legitimately issued certificate, disclosed test secret, or changed
  geometric summary is not by itself a forgery.
- **Quantum security claim:** specify the security experiment, primitive,
  adversary capabilities, resource/query bounds, oracle implementation cost,
  success criterion and proof or reproducible experiment. Reduced-key toy
  simulations are educational controls, not full-strength cryptanalysis.
- **Reproducibility failure:** identify the exact source and result mismatch,
  commands, environment and assumptions. Confirming and adverse results count.

Scope is exclusively synthetic fixtures and designated public review source.
Report security-sensitive findings privately under the target repository's
[Security Policy](https://github.com/Monty-Dabas/Cryptography-Recognition-Ledger-Systems/blob/main/SECURITY.md).
Do not target production systems or publish real secrets. Existing notices
and permissions remain unchanged.

**Current verdict:** the bounded classical checks passed; path-summary
non-uniqueness is demonstrated; no actual quantum attack or full-strength
cryptographic break was performed; unbreakability is NOT PROVED.
