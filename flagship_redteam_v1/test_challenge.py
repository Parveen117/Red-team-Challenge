"""Deterministic exact reference replay and adversarial controls."""
import argparse
import copy
import json
import random
import tempfile
from pathlib import Path
from fractions import Fraction as F
import challenge as c


def check(ok, why):
    if not ok:
        raise AssertionError(why)


def iid(n):
    return c.wire(c.eye(n))


def iel_case(rows, y, t, v, S=None):
    return {"challenge":"IEL-01", "rows":rows, "readings":y, "target":t,
            "value":v,"basis":S or iid(len(t))}


def emk_case(A,B,P,S):
    return {"challenge":"EMK-02","A":A,"B":B,"P":P,"basis":S}


def check_all(upstream=None, source_root=None):
    rng=random.Random(117)
    counts={}
    cases=[
        (iel_case([[1,1]],[5],[1,1],5,[[1,2],[0,1]]),"RELEASE_TYPED_VALUE"),
        (iel_case([[1,1]],[5],[1,1],6),"REJECT_VALUE"),
        (iel_case([[1,1]],[5],[1,0],3),"REQUEST_EVIDENCE"),
        (iel_case([[1,1],[2,2]],[5,11],[1,0],3),"RECHECK_SOURCE"),
        (iel_case([],[],[0,0],0),"RELEASE_TYPED_VALUE"),
        (iel_case([],[],[1,0],0),"REQUEST_EVIDENCE"),
    ]
    expected_verdict=c.HOLD if upstream else "ORACLE_ONLY"
    for sample,expected in cases:
        r=c.evaluate(sample,upstream)
        check(r["oracle"]==expected and r["verdict"]==expected_verdict,r)
    counts["iel_named_cases"]=len(cases)
    histogram={}
    for i in range(512):
        n=rng.randrange(1,5); m=rng.randrange(0,7)
        rows=[[rng.randrange(-3,4) for j in range(n)] for _ in range(m)]
        latent=[rng.randrange(-3,4) for _ in range(n)]
        ys=[sum(x*z for x,z in zip(row,latent)) for row in rows]
        if m and i%5==0:
            rows.append(rows[0][:]) if m<6 else None
            if len(rows)>m: ys.append(ys[0]+1)
        t=[rng.randrange(-3,4) for _ in range(n)]
        if rows and i%4==0: t=rows[0][:]  # force replayable releases and rejections
        v=sum(x*z for x,z in zip(latent,t))+(i%3==0)
        S=iid(n)
        if n>1: S[0][1]=rng.randrange(-3,4)
        sample=iel_case(rows,ys,t,v,S)
        r=c.evaluate(sample,upstream)
        check(r["verdict"]==expected_verdict,r)
        histogram[r["oracle"]]=histogram.get(r["oracle"],0)+1
    check(len(histogram)==4,histogram)
    counts["iel_generated"]=512
    counts["iel_generated_outcomes"]=histogram
    if upstream:
        root=Path(source_root)/"covariant/examples/applications"
        registry=c.read(root/"registry.json"); requests=c.read(root/"requests.json")
        frozen=c.read(root/"certificate.json")
        check(len(frozen)==len(requests)==12,"source fixture count")
        for req,previous in zip(requests,frozen,strict=True):
            r=upstream.evaluate(registry,req)
            check(r==previous,"pinned fixture drift")
            check(upstream.replay(registry,r,previous["head"])==previous,"source replay")
        # Form a newly hashed record whose internal IEL commitment is correct,
        # but whose claim verdict is false. Typed replay must reject.
        sample=next(x for x in frozen if x["record"]["tau"]["payload"]["decision"]=="REQUEST_EVIDENCE")
        payload=copy.deepcopy(sample["record"]["tau"]["payload"])
        payload["decision"]="RELEASE_TYPED_VALUE"
        payload["released_value"]=payload["request"]["value"]
        tau=upstream.Transition(payload,1)
        state=upstream.apply(upstream.State(42,0,0),tau)
        entry=upstream.commit_entry(1,"0"*64,state,tau)
        forged={"record":{"tau":tau.to_dict(),"state_after":state.to_dict(),"entry":entry.to_dict()},
                "head":entry.commit_hash}
        try: upstream.replay(registry,forged,forged["head"])
        except ValueError: pass
        else: raise AssertionError("false rehashed verdict admitted")
        counts["iel_pinned_fixtures"]=12
        counts["iel_rehashed_false_release_rejected"]=1
    else:
        counts["iel_pinned_fixtures"]="not run (provide --iel-root)"
    K=[[0,1],[1,0]]; R=[[0,-1],[1,0]]; P=[[1,0],[0,0]]
    r=c.evaluate(emk_case(K,R,P,[[1,2],[0,1]]))
    check(r["kind"]=="FULL_CURVED_REDUCED_FLAT" and r["verdict"]==c.CONTROL,r)
    P3=[["2/3","-1/3","-1/3"],["-1/3","2/3","-1/3"],["-1/3","-1/3","2/3"]]
    r=c.evaluate(emk_case([[1,0,0],[0,0,0],[0,0,0]],[[0,0,0],[0,1,0],[0,0,0]],P3,iid(3)))
    check(r["kind"]=="FULL_FLAT_REDUCED_CURVED" and r["verdict"]==c.CONTROL,r)
    for i in range(256):
        n=rng.randrange(2,5)
        S=iid(n); S[0][1]=rng.randrange(-3,4)
        D=[[int(j==k and j<i%n) for k in range(n)] for j in range(n)]
        P=c.wire(c.mm(c.mm(S,D),c.inverse(S)))
        A,B=([[rng.randrange(-2,3) for j in range(n)] for k in range(n)] for _ in range(2))
        r=c.evaluate(emk_case(A,B,P,S))
        check(r["verdict"] in (c.CONTROL,c.HOLD),r)
    counts["emk_controls"]=2
    counts["emk_matrix_cases"]=256
    # All tests have truly nonreal pair and symmetric bounded perturbations;
    # include boundary saturation (weight norm=1, Im(z)=1/2, cap=1/16).
    for tail in ([[0,0],[0,0]],[["1/16","-1/16"],["-1/16","1/16"]]):
        s={"challenge":"RH-03","z":["1/4","1/2"],"weight":[0,1],
           "tail":tail,"basis":[[1,2],[0,1]]}
        check(c.evaluate(s)["verdict"]==c.HOLD,"RH boundary")
    for i in range(256):
        z=[F(rng.randrange(-4,5),10),F(rng.choice([-4,-3,-2,-1,1,2,3,4]),10)]
        # real nonzero weight ensures an exactly constructible tail radius
        w=F(rng.choice([-3,-2,-1,1,2,3]),2)
        cap=abs(w)*z[1]**2/4
        x,y,t=[cap*F(rng.randrange(-4,5),4) for j in range(3)]
        s=c.wire({"challenge":"RH-03","z":z,"weight":[w,0],
            "tail":[[x,y],[y,t]],"basis":[[1,rng.randrange(-3,4)],[0,1]]})
        check(c.evaluate(s)["verdict"]==c.HOLD,s)
    counts["rh_boundary_cases"]=2
    counts["rh_perturbation_cases"]=256
    rta=c.rta_replay()
    counts["rta_pair_comparisons"]=rta["pair_comparisons"]
    for e in ([0,0],["1/2","-1/4"],["1/2",0]):
        b=c.bits(tuple(c.q(x) for x in e))
        sample={"challenge":"RTA-04","mode":"better_code","epsilon":e,"width":b-1,
                "words":[i%(2**(b-1)) for i in range(64)]}
        v=c.evaluate(sample)
        check(v["verdict"]==c.HOLD and v["collision"],v)
    counts["rta_undersized_code_controls"]=3
    invalid=[
        iel_case([[1,1]],[5],[1,1],5,[[1,1],[1,1]]),
        iel_case([[1,1]],[5],[True,1],5),
        emk_case(K,R,[[1,1],[0,1]],iid(2)),
        {"challenge":"RH-03","z":["1/4",0],"weight":[1,0],"tail":[[0,0],[0,0]],"basis":iid(2)},
        {"challenge":"RH-03","z":["1/4","1/2"],"weight":[1,0],"tail":[[1,0],[0,0]],"basis":iid(2)},
        {"challenge":"RTA-04","mode":"collision","epsilon":[-1,0],"left":[1,7],"right":[7,1],"axis":0},
        {"challenge":"RTA-04","mode":"collision","epsilon":[0,0],"left":[True,7],"right":[7,1],"axis":0},
    ]
    for s in invalid:
        try: c.evaluate(s,upstream)
        except ValueError: pass
        else: raise AssertionError(("invalid admitted",s))
    counts["invalid_controls"]=len(invalid)
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/"duplicates.json"
        for text in ('{"challenge":"IEL-01","challenge":"RH-03"}','{"x":1.0}','{"x":NaN}'):
            path.write_text(text)
            try: c.read(path)
            except ValueError: pass
            else: raise AssertionError(("wire accepted",text))
    counts["wire_rejections"]=3
    return {"status":"PASS","counts":counts}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--iel-root")
    args=p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        upstream=c.verified_upstream(args.iel_root,d) if args.iel_root else None
        print(json.dumps(check_all(upstream,args.iel_root),sort_keys=True,indent=2))
