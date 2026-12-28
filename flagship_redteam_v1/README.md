# CELEXTRIX Flagship Falsification Suite v1

**Four independent adversarial targets from the existing framework.** The challenge is to falsify a published finite implication, find an implementation disagreement, or exhibit an improved transport code under the same contract. These are precise, runnable challenges, not a claim that every security system or physical theory is unbreakable.

| ID | Challenge | Winning finding |
|---|---|---|
| IEL-01 | Evidence before action: Covariant IEL | A pinned implementation releases an unforced value, misclassifies a valid obligation, rejects an admissible case unexpectedly, or changes its verdict under an invertible change of coordinates. |
| EMK-02 | Hidden curvature and observer covariance | An exact rational idempotent cut violates the retained-complement identity or its basis covariance. Deliberate blindness controls are separate valid scientific examples. |
| RH-03 | Two-dimensional spectral obstruction | An admissible nonreal pair with a sufficiently bounded symmetric residual has a nonnegative determinant, or an invertible real basis removes the negative determinant. |
| RTA-04 | Relational Internet: zero-error transport | Two distinct phase pairs with a shared admissible receiver reading receive the same published word, or a complete alternative code uses fewer bits and passes every conflict. |

The first target compares the actual pinned Covariant IEL application gate with a separately implemented rank oracle; the last independently reconstructs the complete seven-boundary graph and checks the pinned source's color tables. EMK and RH are transparent mathematical challenge/reference surfaces; they do not depend on a secret oracle.

## From mathematical challenge to engineering solution

The purpose of the suite is not simply to find data that can defeat a checker. It is to test the conditions under which a useful distinction cannot be lost: whether evidence forces a decision, whether a reduced model omits an essential interaction, whether a spectral sign survives a bounded perturbation, and whether a transmitted word supplies exactly the missing distinction. These are foundational components for engineering reliable systems. They complement rather than replace authentication, encryption, authorization, calibration and experimental testing.

| ID | Reader-facing question | What the result enables |
| --- | --- | --- |
| IEL-01 | Can an AI or automated service confidently release a value that the evidence does not determine? | Evidence-controlled decisions and replayable receipts for typed claims. |
| EMK-02 | Can a sensor or reduced model report everything as normal while an unobserved interaction changes the underlying model? | Observability analysis and principled selection of complementary information. |
| RH-03 | Can a change of coordinates or bounded residual conceal an indefinite spectral pair? | Robust sign certificates in the specified moment model. |
| RTA-04 | How many new bits does a receiver actually need, given what it already knows? | Exact resource-aware, zero-error communication in the declared finite transport model. |

## Run locally

Python 3.11 or later; no packages, network, live targets or privileged access are needed for the finite verifier.

```sh
python3 -B flagship_redteam_v1/test_challenge.py
python3 -B flagship_redteam_v1/challenge.py --replay-rta
python3 -B flagship_redteam_v1/challenge.py flagship_redteam_v1/examples/emk-hidden.json
python3 -B flagship_redteam_v1/challenge.py flagship_redteam_v1/examples/rh-pair.json
python3 -B flagship_redteam_v1/challenge.py flagship_redteam_v1/examples/rta-collision-attempt.json
```

To challenge the actual IEL implementation, obtain a trusted public checkout at the pinned revision. Only the hash-verified source subset is copied into a temporary directory and imported.

```sh
git clone https://github.com/Parveen117/IEL-Information-Entropy-Ledger.git ../iel-flagship
git -C ../iel-flagship checkout --detach 0bb38891f6512ab2d09cca6973a12fa1e2dbad47
python3 -B flagship_redteam_v1/test_challenge.py --iel-root ../iel-flagship
python3 -B flagship_redteam_v1/challenge.py flagship_redteam_v1/examples/iel-ambiguous.json --iel-root ../iel-flagship
```

Without that checkout, IEL returns `ORACLE_ONLY`, not an implementation verdict. The source manifest records Git object identities and SHA-256 hashes; no submitted implementation is executed. Use the original trusted checkout, not an arbitrary executable artifact.

## IEL-01 — Break evidence before action

**Why it matters — computable trust for real decisions.** Imagine a bank has authenticated records showing that two transactions total 5 units. A system proposes that one transaction was 3 units. The sum alone cannot establish that assertion: multiple compatible histories remain. The gate proves whether the claim is forced, contradicted or unresolved instead of trusting confidence, presentation or a newly calculated hash.

- **Applications:** numeric AI answer certification, payment reconciliation, examination totals, equipment readings and regulated approval workflows. A verified answer can carry the observation contract, its exact verdict and a replayable receipt.
- **Engineering mechanism:** use independently authenticated observations as an operator-controlled registry; evaluate the proposed exact value; request a missing observation or withhold the release when the evidence is insufficient. Typed replay checks the decision itself, not merely a commitment to it. Coordinate covariance keeps the verdict consistent across equivalent declared representations.
- **Present boundary:** the pinned gate works for exact rational linear observations and typed claims. Authentication, access controls, selecting the right claim, nonlinear or noisy evidence and legally valid authorization require domain-specific integration. A mathematically certified total is not by itself permission to transfer money.

**Source:** [Covariant IEL application-gate theorem and operational contract](https://github.com/Parveen117/IEL-Information-Entropy-Ledger/blob/0bb38891f6512ab2d09cca6973a12fa1e2dbad47/covariant/APPLICATION_GATE.md) · [actual gate](https://github.com/Parveen117/IEL-Information-Entropy-Ledger/blob/0bb38891f6512ab2d09cca6973a12fa1e2dbad47/covariant/application_gate.py).

Let the operator's exact observation contract be `Ax=y`, with a proposed equality `tx=v`. The independent oracle compares the ranks of the coefficient and augmented matrices. If observations are inconsistent, recheck; if the claim cannot hold in any completion, reject; if it holds in all completions, release; otherwise request evidence. If `x=S u` with invertible S, the systems `Ax=y, tx=v` and `ASu=y, tSu=v` have bijective solution sets. All four verdicts are invariant, not merely correct on a sample.

**Submission:** specify `rows, readings, target, value, basis` exactly as in [iel-ambiguous.json](examples/iel-ambiguous.json). The verifier runs the real pinned gate in both frames, requires typed replay, and compares both decisions and their released values with the independent reference. The sample has a correct sum but no determination of an individual component. The generated ledger is a synthetic local receipt; using its own head for replay is not evidence of external anchoring. A separately anchored head and authentic observations remain deployment requirements.

The source-replay tests also produce a freshly committed but false release, using the genuine IEL commitment routine; typed replay must reject it. This is stronger than checking the digest alone. It does not prove security of arbitrary AI-generated text, private accounts or authorization.

## EMK-02 — Break the retained-complement identity

**Why it matters — safety beyond the visible reading.** A system observed through only a subset of its state can appear flat or settled even when the full ordered dynamics are not. Conversely, a reduced observation can exhibit a nonzero commutator even if the full one vanishes. The missing contribution is an explicit complement term, not a vague appeal to hidden information.

- **Applications:** engineering diagnostics, sensor and observer design, coupled-system monitoring, model reduction, quantum-control verification and simulation assurance. For example, if a reduced controller model claims that two successive actions commute, the correction identifies the intermediate discarded-channel contribution that must be evaluated before accepting the claim.
- **Engineering mechanism:** declare the retained projector and all required operator products; measure or reconstruct complementary contributions; use the identity to reconcile full and reduced model responses, including equivalent changes of reference. This provides a precise model-validation obligation.
- **Present boundary:** the general identity is algebraic for an idempotent projector and compatible actions; the challenge uses exact 2–4 dimensional rational matrices. Determining physical operators, observability, stability, sensor noise and real-world safety outcomes must be tested separately. A flat reduced readout alone is not a safety certificate.

**Source:** [R8.1, native EMK compression and observation](https://github.com/Parveen117/Recognition-Physics-Derivations/blob/8f7e93066c3ee319cd3c34783ba992dfaabd2afd/02-relational-response/CURVATURE_OBSERVATION_R8.md).

Let A and B be rational square actions on the same carrier, P an exact idempotent and Q=I-P. Insert I=P+Q between each product in the full commutator:

```text
[PAP,PBP] = P[A,B]P - (PAQBP - PBQAP).
```

The retained-complement term is the missing curvature in the projection. Conjugate all three operators by any invertible S; every term conjugates by S since adjacent inverse factors cancel. No orthogonality hypothesis is needed.

**Submission:** give A, B, P and basis S of dimension 2–4, exact rational entries. Two built-in negative controls show full curved/reduced flat and full flat/reduced curved. Both are expected, and finding another is a blindness control, not a contradiction. A valid failure of the identity or of its covariance is a mathematical/reference-computation finding. The reduced-flat case does not prove that the full commutator is zero; no physical gravity or variable-projector law is asserted.

## RH-03 — Break the two-dimensional spectral obstruction

**Why it matters — verification that survives a change of representation.** A large spectral model may contain an indefinite contribution that is hard to see among other modes. Once a conjugate nonreal pair is isolated with a certified residual bound, the sign of its two-dimensional moment block cannot be made positive by an invertible real change of basis.

- **Applications:** proof verification, spectral numerical algorithms and scientific-model assurance in domains where a moment representation and controlled residual are available. A verification tool can require a robust negative-determinant witness rather than trusting an apparent sign from a single coordinate representation or floating-point output.
- **Engineering mechanism:** construct the appropriate two-observer compression, independently certify the residual bound, calculate an exact or rigorously enclosed determinant, and retain a reproducible sign certificate. The same conditional test can be reviewed by different implementations.
- **Present boundary:** this is a rigorous finite obstruction drawn from the RH development, not a claim that every spectral anomaly has been isolated, that a general control system is unstable, or that RH is proved. Actual-source separation, the all-order positivity condition and domain-adapter validation remain distinct. Its immediate application is mathematical assurance; broader engineering use depends on a valid spectral model.

**Source:** [Publications D1–D3: finite observer detection](https://github.com/Parveen117/Publications/blob/07dc290add2577dd9f95d27d352f4cf00e0c8f70/RH_FINITE_OBSERVER_DETECTOR.md).

For a nonreal point z=x+iy inside the unit disk and nonzero complex weight w, the real symmetric pair moment matrix is

```text
P = [[2 Re(w),   2 Re(w z)],
     [2 Re(w z), 2 Re(w z²)]]
det P = -4 |w|² y² < 0.
```

The factorization using columns (1,z) and (1,conjugate(z)) proves the determinant identity. The D2 tail bound gives a useful genuinely quantitative challenge: add any real symmetric error E with each entry bounded by |w| y²/4. With v = max |Eij|/|w|, expand the determinant to obtain

```text
det(P+E)/|w|² ≤ -4 y² + 8 v + 2 v²
             ≤ -2 y² + y⁴/8 < 0.
```

Since |z|<1, 0<y²<1. Congruence by an invertible real S multiplies the determinant by det(S)²; no change of basis can remove the sign. The exact checker never computes floating-point magnitudes: it checks 16 Eij² ≤ |w|² y⁴ and calculates determinants rationally.

**Submission:** [rh-pair.json](examples/rh-pair.json) declares z and weight as real/imaginary pairs, a symmetric tail and an invertible real basis. The admitted tail bound matters: a large, unconstrained tail can mask the pair. This is the local algebraic part of the actual-source D1/D2 argument, not an actual detected off-line zeta zero, a fixed-size RH test or a proof of RH. The actual-source isolation and all-order positivity conditions remain separate.

## RTA-04 — Break the Relational Internet transport limit

**Why it matters — send missing knowledge, not redundant information.** Two endpoints may already share a great deal of information. A useful message need only distinguish the possibilities that remain compatible with the receiver's reading. If a sender uses fewer bits than the proved lower bound, at least two required answers become indistinguishable; if it uses the certified encoder, every admitted ambiguity is resolved.

- **Applications:** low-bandwidth and intermittently connected systems, distributed sensors, resource-constrained devices, revision transfer and future relational-communication protocols. The exact 2/4/6-bit model is a concrete example of communication adapted to receiver knowledge and uncertainty.
- **Engineering mechanism:** establish shared side information, construct the ambiguity graph from the declared observation model, choose a verified code, and increase the message width as observation error crosses a certified threshold. A decoder must reject inconsistent words or readings.
- **Present boundary:** the published threshold applies to the 64 phase pairs, four common-axis receivers and independent bounded coordinate errors; it neither guarantees universal compression nor counts headers, authentication, side-information acquisition or error-recovery overhead. The Relational Internet implementation contains local SETU exchanges and simulated phase transport. Operational networking and physical quantum links need their own end-to-end tests.

**Source:** [Relational Transport Algebra RTA-1–5](https://github.com/Parveen117/quantum-classical-provisional/blob/2cc96563ffe4592e56f1c17b626b1c0a551c1ed9/rta/PROOFS.md) · [frozen source certificate](https://github.com/Parveen117/quantum-classical-provisional/blob/2cc96563ffe4592e56f1c17b626b1c0a551c1ed9/rta/certificate.json).

The finite source consists of 64 ordered pairs of 8 phase labels. Four receivers have different axes; each receiver shares the **same** axis across the two positions. Each true cosine reading can vary independently by at most epsilon, including endpoints. Two different target pairs conflict exactly when their intervals overlap in both coordinates for at least one common axis. A single fixed-width common word must separate every conflict; equivalently it is a proper coloring of that graph.

At zero radius the published four-word encoder meets a four-clique. At the first threshold (1−1/√2)/2, a nine-clique forces at least four bits; at 1/2 a 34-clique forces at least six bits. The published encoders attain those widths. The exact minima are therefore 2, 4 and 6 bits. All graph changes occur at seven half-distances; the independent reference checks every unordered pair at each boundary, the exact clique witnesses and the source encoder table. It performs 14,112 pair comparisons in Q(√2), using no approximation.

Two modes are admitted:

- `collision`: choose radius, two distinct label pairs and a common receiver axis. Find a shared reading with equal published words. The [example](examples/rta-collision-attempt.json) is an intentional unsuccessful attempt.
- `better_code`: submit radius, an integer width strictly below the theorem's width, and 64 words in (j,k) lexicographic order, in the range 0..2^width−1. Every conflict is independently checked; an invalid code returns a particular colliding pair.

The radius is a two-element coefficient list representing a+b√2, not an imprecise decimal. This is a zero-error coding result with declared receiver side information. Not a claim of physical quantum networking, faster-than-light communication, lower total wire traffic or universal compression. Receiver knowledge is a resource.

## Admission and results

- UTF-8 JSON, at most 64 KiB; exact field sets; duplicate keys, floats, NaN and booleans as integers are rejected. Use JSON integers or reduced canonical rational strings (e.g. "1/3"; use integer 2, not "2/1"). Input numerators and denominators are bounded by 10^9. The same input bounds apply to transformed IEL contracts. No executable payloads are admitted.
- `COUNTEREXAMPLE` (exit 1): candidate meets the advertised break predicate, subject to independent reproduction and review. `PINNED_IMPLEMENTATION_DEFECT` (exit 1): valid IEL contract unexpectedly fails in the pinned gate. Neither is automatically a theorem refutation.
- `NO_COUNTEREXAMPLE`, `BLINDNESS_CONTROL`, `ORACLE_ONLY` (exit 0): distinct non-break categories. `INVALID` (exit 2): outside the grammar or theorem conditions. A failure of the harness itself is a separate reproducibility finding.
- Report the exact commit, source revision, complete non-secret JSON, output and proof/reproduction in a repository issue titled `Flagship v1 / <ID>: <finding>`. A clean finite campaign is not a proof; the mathematical guarantees come from the derivations. Verifier defects, scope ambiguities, or genuine contradictions are welcome.
- Do not attack any live service, account, hardware or third-party infrastructure. This is authorization to test only these offline artifacts. The existing v1–v4 and SETU targets remain unchanged and separately scoped.

## Reproducibility

[Local exact replay record](local_replay.json) distinguishes generated controls, actual source fixtures and RTA exhaustive pair comparisons. The deterministic campaign is seeded (117) and the CI workflow replays the independent verifier and pinned IEL source on Python 3.11 and 3.13. CI is not independent academic validation; see live checks at the exact release commit.

The source links are pinned; no claim that the mathematics of matrix inversion, determinant factorization or graph coloring originated here is made. Their role in the framework is tested through the specific recognition, evidence and transport contracts.
