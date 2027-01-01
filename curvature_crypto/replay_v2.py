"""Offline red-team challenge for exact seam memory + standard ML-DSA-65."""
import argparse
from dataclasses import replace
import hashlib
import itertools
import json
from pathlib import Path
import sys

from replay import PINS, require

SOURCE_COMMIT = "916321170d55abe014209d0bef726afa46b44db0"
V2_PIN = "333e4180d42722ecc1b4e4d45bbaa56c5ef58d6feb0fd1e13d6dcec26f2956f8"


def run(checkout):
    root = Path(checkout).resolve()
    pins = dict(PINS, **{"seam_path_v2.py": V2_PIN})
    for name, digest in pins.items():
        file = root / "crypto_native_ledger_pro" / name
        require(file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest() == digest,
                "source pin " + name)
    sys.path.insert(0,str(root))
    import cryptography
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric import mldsa
    from crypto_native_ledger_pro import seam_path_v2 as v2
    require(Path(v2.__file__).resolve() == root/"crypto_native_ledger_pro/seam_path_v2.py",
            "pinned source import")

    def path(p,c=(),record="public-1"):
        return v2.SeamPath(p,c,8,"red-team",record,"0"*64)
    # First pair is the v1 collision rescaled to exact tick steps.
    # Second pair has identical *v2 visible readout* and initial tangent;
    # it differs only in the ordered signed turns.
    pairs = [
        (path((0,1,2),(1,-1)),path((0,2,4),(3,-3))),
        (path((0,1,3,3,4)),path((0,1,1,3,4))),
        (path((0,1,2),(1,-1)),path((0,1,2),(-1,1))),
        (path((0,8,0)),path((0,0,0))),
    ]
    for a,b in pairs:
        require(v2.encode_path(a)!=v2.encode_path(b), "complementary path distinction")
        require(v2.decode_path(v2.encode_path(a))==a and v2.decode_path(v2.encode_path(b))==b,
                "exact reconstruction")
    require(json.loads(v2.encode_path(pairs[1][0]))["visible"]==
            json.loads(v2.encode_path(pairs[1][1]))["visible"], "equal visible control")
    require(json.loads(v2.encode_path(pairs[2][0]))["visible"]==
            json.loads(v2.encode_path(pairs[2][1]))["visible"], "equal holonomy control")

    seen = set()
    for n in range(1,5):
        for p in itertools.product(range(-2,3),repeat=n):
            for m in range(3):
                for c in itertools.product((-1,0,1),repeat=m):
                    x = path(p,c)
                    enc = v2.encode_path(x)
                    require(enc not in seen,"finite collision")
                    require(v2.decode_path(enc)==x,"finite reconstruction")
                    seen.add(enc)
    require(len(seen)==10140,"independent carrier count")

    key=mldsa.MLDSA65PrivateKey.generate()
    wrong=mldsa.MLDSA65PrivateKey.generate().public_key()
    counts = {"valid_signature_accepted":0,"path_substitution_refused":0,
              "connection_substitution_refused":0,"wrong_public_key_refused":0,
              "signature_edit_refused":0,"context_substitution_refused":0,
              "noncanonical_refused":0,"derived_summary_edit_refused":0}
    for i in range(32):
        a=path((i,i+1,i+2),(1,-1),f"public-{i}")
        data,sig=v2.sign_path(key,a)
        kw=dict(expected_scope=a.scope,expected_record_id=a.record_id,
                expected_payload_anchor=a.payload_anchor)
        require(v2.verify_path(key.public_key(),data,sig,**kw)==a,"genuine signature")
        counts["valid_signature_accepted"]+=1
        altered_turn=v2.encode_path(replace(a,phase_ticks=(i,i+2,i+4)))
        altered_connection=v2.encode_path(replace(a,connection_ticks=(-1,1)))
        changed_context=replace(a,record_id="different-record")
        changed_summary=json.loads(data);changed_summary["visible"]["end_phase"]^=1
        altered_summary=json.dumps(changed_summary,sort_keys=True,separators=(",",":")).encode("ascii")
        cases=[
            ("path_substitution_refused",key.public_key(),altered_turn,sig,kw,InvalidSignature),
            ("connection_substitution_refused",key.public_key(),altered_connection,sig,kw,InvalidSignature),
            ("wrong_public_key_refused",wrong,data,sig,kw,InvalidSignature),
            ("signature_edit_refused",key.public_key(),data,bytes([sig[0]^1])+sig[1:],kw,InvalidSignature),
            ("context_substitution_refused",key.public_key(),v2.encode_path(changed_context),sig,
                dict(kw,expected_record_id="different-record"),InvalidSignature),
            ("noncanonical_refused",key.public_key(),data+b" ",sig,kw,ValueError),
            ("derived_summary_edit_refused",key.public_key(),altered_summary,sig,kw,ValueError),
        ]
        for name,pk,msg,s,kws,err in cases:
            try:v2.verify_path(pk,msg,s,**kws)
            except err:counts[name]+=1
            else:raise RuntimeError("unexpected acceptance: "+name)
    # Explicit boundary: pure signature verification is not replay state.
    require(v2.verify_path(key.public_key(),data,sig,**kw)==a,"identical record re-verifies")
    return {
        "source_commit":SOURCE_COMMIT,"source_sha256":pins,
        "codec":{"distinct_finite_roundtrips":len(seen),"full_record_aliases":0,
                 "targeted_distinct_pairs":len(pairs),"same_visible_summary_controls":2},
        "signature_algorithm":"ML-DSA-65","cryptography_version":cryptography.__version__,
        "signature_bytes":3309,"synthetic_signature_controls":counts,
        "identical_signed_record_reverifies":True,"production_replay_protection":False,
        "quantum_hardware_used":False,
        "quantum_security":"conditional classical-query QEUF-CMA reduction to ML-DSA-65",
        "unconditional_quantum_hardness_proved":False,
    }


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--crypto-checkout",required=True)
    ap.add_argument("--verify",type=Path)
    a=ap.parse_args(); result=run(a.crypto_checkout)
    if a.verify:require(json.loads(a.verify.read_text())==result,"recorded result drift")
    print(json.dumps(result,indent=2,sort_keys=True))
