"""Exact native observer comparison red-team replay against an independent matrix oracle."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys

from replay import PINS, require

SOURCE_COMMIT="b6fa6c1ae703aea3b1cb498f0b7bc886b0e932a7"
GUARD_PIN="50b745ebaacd7df3887c608ab6a300d536ace1d157d0a5a60d63d75e55296ed3"


def matrix(x):
    a,b,c,d=x
    return ((a+b,d-c),(c+d,a-b))


def mm(a,b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2))
                 for i in range(2))


def oracle(seq):
    p=((1,0),(0,1))
    result=[]
    for x in seq:
        p=mm(matrix(x),p)
        result.append(p)
    return result


def run(checkout):
    root=Path(checkout).resolve()
    pins=dict(PINS,**{"native_observer_guard.py":GUARD_PIN})
    for name,digest in pins.items():
        p=root/"crypto_native_ledger_pro"/name
        require(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==digest,"source pin "+name)
    sys.path.insert(0,str(root))
    from crypto_native_ledger_pro import native_observer_guard as g
    require(Path(g.__file__).resolve()==root/"crypto_native_ledger_pro/native_observer_guard.py",
            "pinned guard module")
    counts={"unchanged_histories_accepted":0,"one_step_interventions_held":0,
            "prefix_matrix_oracle_histories":0,"same_endpoint_changed_interventions":0,
            "common_frame_verdicts":0}
    alphabet=(g.I,g.K,g.R,g.RK)
    for a in itertools.product(alphabet,repeat=4):
        pa=oracle(a)
        require([matrix(x) for x in g.prefix_records(a)]==pa,"matrix oracle")
        counts["prefix_matrix_oracle_histories"]+=1
        require(g.compare_observer_paths(a,a)=="MATCH","same path")
        counts["unchanged_histories_accepted"]+=1
        for i in range(4):
            for x in alphabet:
                if x==a[i]:continue
                b=a[:i]+(x,)+a[i+1:]
                require(oracle(b)!=pa,"oracle distinct")
                require(g.compare_observer_paths(a,b)=="HOLD_OBSERVED_INTERVENTION","changed path")
                counts["one_step_interventions_held"]+=1
        # Insert a nontrivial R/R^-1 loop where expected identity is supplied.
        expected=a+(g.I,g.I)
        observed=a+(g.R,g.inverse(g.R))
        require(oracle(expected)[-1]==oracle(observed)[-1],"endpoint cancellation")
        require(g.compare_observer_paths(expected,observed)=="HOLD_OBSERVED_INTERVENTION",
                "cancelled endpoint is not same history")
        counts["same_endpoint_changed_interventions"]+=1
        gauge=((2,1,0,0),g.K,g.R,g.RK,g.I,g.R,g.K)
        ga,gb=g.change_reference(expected,gauge),g.change_reference(observed,gauge)
        require(g.compare_observer_paths(ga,gb)=="HOLD_OBSERVED_INTERVENTION","common frame")
        require(g.compare_observer_paths(ga,ga)=="MATCH","common frame same path")
        counts["common_frame_verdicts"]+=2
    require(g.compare_observer_paths((g.I,),(g.I,g.K))=="HOLD_EVENT_SCHEDULE_MISMATCH",
            "event schedule")
    return {"source_commit":SOURCE_COMMIT,"source_sha256":pins,"counts":counts,
            "event_schedule_mismatch_held":True,
            "scope":"finite exact group-valued supplied histories; independent 2x2 matrix oracle",
            "trusted_expected_path_and_faithful_observed_input_required":True,
            "passive_physical_observation_or_unconditional_cryptographic_security_proved":False}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--crypto-checkout",required=True)
    p.add_argument("--verify",type=Path)
    a=p.parse_args()
    result=run(a.crypto_checkout)
    if a.verify:require(json.loads(a.verify.read_text())==result,"recorded result drift")
    print(json.dumps(result,sort_keys=True,indent=2))
