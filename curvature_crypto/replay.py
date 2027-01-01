"""Public synthetic curvature recognition red-team replay; no live targets or keys."""
import argparse
from dataclasses import replace
import hashlib
import hmac
import json
import math
from pathlib import Path
import sys

SOURCE_COMMIT = "efb9284e0d153a04d2824761949d5c43c5e77bc8"
PINS = {
    "__init__.py": "a11dc9571777c145c3283896335fe15ca73b28e3089f74bdd89ba4907faa12c7",
    "curvature_safe.py": "ef6c1be03b241c93ad251ae33a5be8ce4bcbca2a78e33d233e90b7a1aff8dcb8",
    "ledger.py": "7c6d5992ae5060c50cbcbf83bc7bc6d92fa51c2ebe70040b7b528981c198e55c",
    "hash_agility.py": "b2307523ccd436416c09f46f8b47ed2917a8b59d7743956da96d04465261b244",
}


def require(condition, name):
    if not condition:
        raise RuntimeError("unexpected result: " + name)


def ideal_search(bits):
    """Classically simulate ideal Grover amplitude evolution, not a QPU/HMAC circuit."""
    size = 1 << bits
    synthetic_key = size // 3  # deliberately public, tiny and never operational
    message = b"public toy challenge"
    tag = hmac.digest(bytes([synthetic_key]), message, "sha256")
    marked = [hmac.compare_digest(hmac.digest(bytes([i]), message, "sha256"), tag)
              for i in range(size)]
    require(sum(marked) == 1, "unique toy marker")
    # Constructed by classical enumeration; quantum query accounting assumes
    # an ideal phase oracle and excludes its reversible implementation cost.
    amp = [1 / math.sqrt(size)] * size
    rounds = int(math.pi / 4 * math.sqrt(size))
    for _ in range(rounds):
        amp = [-a if m else a for a, m in zip(amp, marked)]
        mean = sum(amp) / size
        amp = [2 * mean - a for a in amp]
    probability = sum(a*a for a, m in zip(amp, marked) if m)
    require(abs(sum(a*a for a in amp)-1) < 1e-12, "toy normalization")
    require(probability > .9, "toy amplified success")
    return {"key_bits": bits, "toy_space": size, "ideal_oracle_rounds": rounds,
            "classical_uniform_mean_queries": (size+1)/2,
            "simulated_success_probability": round(probability, 12)}


def replay(checkout):
    root = Path(checkout).resolve()
    for name, digest in PINS.items():
        path = root / "crypto_native_ledger_pro" / name
        require(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest,
                "source pin " + name)
    sys.path.insert(0, str(root))
    from crypto_native_ledger_pro import curvature_safe as curv
    require(Path(curv.__file__).resolve() == root / "crypto_native_ledger_pro/curvature_safe.py",
            "pinned implementation import")
    engine = curv.CurvatureSafeCrypto(b"public synthetic fixture only")
    wrong = curv.CurvatureSafeCrypto(b"different public fixture only")
    counts = {"valid_certificate_accepted": 0, "unsigned_metric_edit_refused": 0,
              "wrong_fixture_key_refused": 0}
    for i in range(32):
        cert = engine.certify(
            payload={"fixture": i}, template="public test", phase=f"fixture-{i}")
        require(engine.verify_certificate(cert)["valid"], "valid certificate")
        counts["valid_certificate_accepted"] += 1
        for name, verifier, candidate in (
            ("unsigned_metric_edit_refused", engine, replace(cert, kappa_emk=cert.kappa_emk+1)),
            ("wrong_fixture_key_refused", wrong, cert),
        ):
            try:
                verifier.verify_certificate(candidate)
            except curv.CurvatureSafeError:
                counts[name] += 1
            else:
                raise RuntimeError("unexpected acceptance: " + name)

    # A geometric summary is not an injective encoding of the raw path.
    # Same public anchors, distinct valid synthetic input paths; issuance ID,
    # timestamp, hash and HMAC are not the path summary.
    args = dict(payload="public payload", template="public template", phase="public phase")
    a = engine.certify(**args, path_phases=[0., .25, .5], connection_steps=[.25, -.25])
    b = engine.certify(**args, path_phases=[0., .5, 1.], connection_steps=[.75, -.75])
    excluded = {"certificate_id", "issued_at_ns", "certificate_hash", "signature"}
    summary_a = {k: v for k, v in a.to_dict().items() if k not in excluded}
    summary_b = {k: v for k, v in b.to_dict().items() if k not in excluded}
    require(summary_a == summary_b, "distinct-path equal-summary counterexample")
    require(engine.verify_certificate(a)["valid"] and engine.verify_certificate(b)["valid"],
            "both legitimately issued fixture certificates verify")
    require(curv.rotation_curvature_from_phases([0., .25, .5])
            != curv.rotation_curvature_from_phases([0., .25, 1.]), "changed-turn positive control")
    require(curv.determinant_holonomy([.25, -.25]) !=
            curv.determinant_holonomy([.25, .25]), "changed-holonomy positive control")
    return {
        "source_commit": SOURCE_COMMIT, "source_sha256": PINS,
        "classical_synthetic_controls": counts,
        "geometry": {
            "changed_turn_detected": True, "changed_holonomy_detected": True,
            "distinct_paths_equal_summary": True,
            "raw_path_identity_inferred_from_summary": False,
            "valid_fixture_certificates": 2,
        },
        "quantum_toy_only": [ideal_search(bits) for bits in (4, 6, 8)],
        "actual_quantum_hardware": False,
        "full_strength_cryptographic_break_demonstrated": False,
        "unbreakability_proved": False,
        "scope": "synthetic recognition/authentication controls and ideal small-key search simulation",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crypto-checkout", required=True)
    parser.add_argument("--verify", type=Path)
    options = parser.parse_args()
    result = replay(options.crypto_checkout)
    if options.verify:
        require(json.loads(options.verify.read_text()) == result, "recorded result drift")
    print(json.dumps(result, indent=2, sort_keys=True))
