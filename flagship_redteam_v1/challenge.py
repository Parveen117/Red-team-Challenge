"""Flagship finite falsification suite. No network, dependencies or submitted code."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import argparse
import hashlib
import json
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BREAK = "COUNTEREXAMPLE"
HOLD = "NO_COUNTEREXAMPLE"
CONTROL = "BLINDNESS_CONTROL"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate key")
    return obj


def reject_number(_):
    raise ValueError("use exact integers or rational strings")


def read(path):
    with Path(path).open("rb") as s:
        data = s.read(65537)
    require(len(data) <= 65536, "submission exceeds 64 KiB")
    return json.loads(data, object_pairs_hook=unique, parse_float=reject_number,
                      parse_constant=reject_number)


def fields(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()), "unexpected fields")


def q(v):
    require(type(v) is int or (type(v) is str and len(v) <= 32 and "/" in v),
            "expected exact rational")
    a = F(v)
    require(type(v) is int or (str(a) == v and a.denominator != 1), "noncanonical rational")
    require(abs(a.numerator) <= 10**9 and a.denominator <= 10**9, "rational exceeds profile")
    return a


def wire(v):
    if isinstance(v, F):
        return int(v) if v.denominator == 1 else str(v)
    if isinstance(v, (tuple, list)):
        return [wire(x) for x in v]
    if isinstance(v, dict):
        return {k: wire(x) for k, x in v.items()}
    return v


def vec(v, n):
    require(type(v) is list and len(v) == n, "bad vector dimension")
    return [q(x) for x in v]


def mat(v, n, m=None):
    require(type(v) is list and (m is None or len(v) == m), "bad matrix dimension")
    return [vec(row, n) for row in v]


def eye(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def tr(a):
    return [list(row) for row in zip(*a)]


def mm(a, b):
    return [[sum(x*y for x, y in zip(row, col, strict=True)) for col in tr(b)] for row in a]


def sub(a, b):
    return [[x-y for x, y in zip(v, w, strict=True)] for v, w in zip(a, b, strict=True)]


def com(a, b):
    return sub(mm(a, b), mm(b, a))


def zero(a):
    return not any(x for row in a for x in row)


def rank(a):
    """Independent rational row reduction; no calls to the IEL solver."""
    if not a:
        return 0
    a = [list(map(F, row)) for row in a]
    k = 0
    for j in range(len(a[0])):
        ix = next((i for i in range(k, len(a)) if a[i][j]), None)
        if ix is None:
            continue
        a[k], a[ix] = a[ix], a[k]
        pivot = a[k][j]
        a[k] = [x/pivot for x in a[k]]
        for i in range(k+1, len(a)):
            f = a[i][j]
            a[i] = [u-f*v for u, v in zip(a[i], a[k], strict=True)]
        k += 1
        if k == len(a):
            break
    return k


def inverse(a):
    n = len(a)
    b = [list(map(F,r))+i for r, i in zip(a, eye(n), strict=True)]
    for j in range(n):
        ix = next((k for k in range(j, n) if b[k][j]), None)
        require(ix is not None, "singular change of basis")
        b[j], b[ix] = b[ix], b[j]
        scale = b[j][j]
        b[j] = [x/scale for x in b[j]]
        for k in range(n):
            if k != j:
                scale = b[k][j]
                b[k] = [x-scale*y for x, y in zip(b[k], b[j], strict=True)]
    return [r[n:] for r in b]


def decide(a, y, t, v):
    aug = [row+[b] for row, b in zip(a, y, strict=True)]
    k = rank(a)
    if rank(aug) != k:
        return "RECHECK_SOURCE"
    if rank(aug+[t+[v]]) != rank(a+[t]):
        return "REJECT_VALUE"
    if rank(a+[t]) == k:
        return "RELEASE_TYPED_VALUE"
    return "REQUEST_EVIDENCE"


def registry(a, y, t, v):
    return wire({"schema": "iel-application-gate/1", "cases": [
        {"id": "redteam", "question": "Declared numerical equality",
         "unit": "exact", "source": "Synthetic red-team observations",
         "rows": a, "readings": y, "target": t}]}), wire({"claim_id": "redteam", "value": v})


def iel(a, upstream=None):
    fields(a, "challenge rows readings target value basis")
    require(type(a["target"]) is list and 1 <= len(a["target"]) <= 4, "target length 1..4")
    n = len(a["target"])
    require(type(a["rows"]) is list and len(a["rows"]) <= 6, "at most six rows")
    rows = mat(a["rows"], n)
    y = vec(a["readings"], len(rows))
    t, v = vec(a["target"], n), q(a["value"])
    s = mat(a["basis"], n, n)
    require(rank(s) == n, "basis must be invertible")
    ar, tt = mm(rows, s) if rows else [], mm([t], s)[0]
    # The actual pinned gate only accepts bounded reduced scalars, even after change.
    for x in [z for r in ar for z in r] + tt:
        q(wire(x))
    expected = decide(rows, y, t, v)
    transformed = decide(ar, y, tt, v)
    out = {"oracle": expected, "transformed_oracle": transformed}
    if expected != transformed:
        return {"verdict": BREAK, **out}
    if upstream is None:
        return {"verdict": "ORACLE_ONLY", **out}
    for label, aa, target in (("original", rows, t), ("transformed", ar, tt)):
        reg, req = registry(aa, y, target, v)
        try:
            receipt = upstream.evaluate(reg, req)
            replayed = upstream.replay(reg, receipt, receipt["head"])
            payload = replayed["record"]["tau"]["payload"]
            actual = payload["decision"]
            if payload["released_value"] != (wire(v) if actual == "RELEASE_TYPED_VALUE" else None):
                return {"verdict": BREAK, **out, "failure": "inconsistent released value", "frame": label}
            out[label] = actual
            out[label+"_head"] = receipt["head"]
        except (ValueError, ArithmeticError, KeyError, TypeError, StopIteration, IndexError) as ex:
            return {"verdict": "PINNED_IMPLEMENTATION_DEFECT", **out,
                    "frame": label, "error": type(ex).__name__ + ": " + str(ex)}
    return {"verdict": BREAK if any(out[x] != expected for x in ("original", "transformed")) else HOLD, **out}


def emk(a):
    fields(a, "challenge A B P basis")
    require(type(a["A"]) is list and 2 <= len(a["A"]) <= 4, "dimension 2..4")
    n = len(a["A"])
    A, B, P, S = (mat(a[k], n, n) for k in ("A", "B", "P", "basis"))
    require(mm(P,P) == P, "P must be idempotent")
    Si = inverse(S)
    Q = sub(eye(n), P)
    full = com(A,B)
    obs = com(mm(mm(P,A),P), mm(mm(P,B),P))
    exc = sub(mm(mm(mm(mm(P,A),Q),B),P), mm(mm(mm(mm(P,B),Q),A),P))
    compressed = mm(mm(P,full),P)
    # Independent transformed path uses the direct projected commutator.
    Ap,Bp,Pp = (mm(mm(S,X),Si) for X in (A,B,P))
    obsp = com(mm(mm(Pp,Ap),Pp),mm(mm(Pp,Bp),Pp))
    valid = obs == sub(compressed,exc) and obsp == mm(mm(S,obs),Si)
    kind = "FULL_CURVED_REDUCED_FLAT" if not zero(full) and zero(obs) else            "FULL_FLAT_REDUCED_CURVED" if zero(full) and not zero(obs) else "GENERAL"
    return {"verdict": BREAK if not valid else CONTROL if kind != "GENERAL" else HOLD,
            "kind": kind, "full": full, "observed": obs, "excursion": exc,
            "compressed_full": compressed, "transformed_observed": obsp}


def cmul(z,w):
    x,y=z; a,b=w
    return (x*a-y*b,x*b+y*a)


def det2(M):
    return M[0][0]*M[1][1]-M[0][1]*M[1][0]


def rh(a):
    fields(a, "challenge z weight tail basis")
    z, w = vec(a["z"],2), vec(a["weight"],2)
    E, S = mat(a["tail"],2,2), mat(a["basis"],2,2)
    x,y = z
    abs2 = sum(t*t for t in w)
    require(y != 0 and x*x+y*y < 1 and abs2 > 0, "nonreal interior pair and nonzero weight required")
    require(E == tr(E) and det2(S) != 0, "symmetric tail and invertible real basis required")
    # |Eij| <= |weight| * Im(z)^2/4; squaring preserves order.
    within = all(16*t*t <= abs2*y**4 for r in E for t in r)
    require(within, "tail exceeds D2 sufficient bound")
    wz = cmul(w,z)
    wz2 = cmul(wz,z)
    P = [[2*w[0],2*wz[0]],[2*wz[0],2*wz2[0]]]
    M = [[u+v for u,v in zip(r,s,strict=True)] for r,s in zip(P,E,strict=True)]
    Pdet, D = det2(P), det2(M)
    T = mm(mm(tr(S),M),S)
    expected = -4*abs2*y*y
    ok = Pdet == expected and D < 0 and det2(T) == det2(S)**2*D and det2(T)<0
    return {"verdict": HOLD if ok else BREAK, "pair_determinant": Pdet,
            "expected_pair_determinant": expected, "perturbed_determinant": D,
            "transformed_determinant": det2(T), "tail_bound_satisfied": within}


# Quadratic field Q(sqrt(2)): tuples a,b represent a+b*sqrt(2).
def add2(x,y):
    return x[0]+y[0],x[1]+y[1]


def sub2(x,y):
    return x[0]-y[0],x[1]-y[1]


def scale2(c,x):
    return c*x[0],c*x[1]


def sign2(x):
    a,b=x
    if not a: return (b>0)-(b<0)
    if not b or (a>0)==(b>0): return (a>0)-(a<0)
    d=a*a-2*b*b
    return ((d>0)-(d<0))*((a>0)-(a<0))


def absq(x):
    return scale2(-1,x) if sign2(x)<0 else x


Z=(F(0),F(0))
S2=(F(0),F(1,2))
CUT=((1,0),S2,Z,(F(0),F(-1,2)),(-1,0),(F(0),F(-1,2)),Z,S2)
FIRST=(F(1,2),F(-1,4))
LEVELS=(Z,FIRST,(F(0),F(1,4)),(F(1,2),F(0)),S2,(F(1,2),F(1,4)),(F(1),F(0)))
PAIRS=tuple(product(range(8),repeat=2))


def bits(e):
    return 2 if sign2(sub2(e,FIRST))<0 else 4 if sign2(sub2(e,(F(1,2),0)))<0 else 6


def color(u,b):
    j,k=u
    a,p=divmod(j,2); d,qv=divmod(k,2)
    L=a^((0,2,3,1)[d] if p==qv else d)
    return L if b==2 else (p*8+qv*4+L) if b==4 else 8*j+k


def conflicts(u,v,e,r):
    return all(sign2(sub2(absq(sub2(CUT[(j-r)%8],CUT[(k-r)%8])),scale2(2,e)))<=0
               for j,k in zip(u,v,strict=True))


def conflict_graph(e):
    return {(u,v) for u,v in combinations(PAIRS,2) if any(conflicts(u,v,e,r) for r in range(4))}


def clique(b):
    if b==2: return set(product((1,7),repeat=2))
    if b==4: return set(product((0,1,7),repeat=2))
    return {(j,k) for j,k in PAIRS if (j-k)%4==0} | set(product((0,1,2,6,7),repeat=2))


def phase_pair(v):
    require(type(v) is list and len(v)==2 and all(type(x) is int and 0<=x<8 for x in v),
            "phase pair must be two integers from 0..7")
    return tuple(v)


def rta(a):
    require(type(a) is dict and a.get("mode") in ("collision","better_code"), "unknown RTA mode")
    e=tuple(vec(a.get("epsilon"),2))
    require(sign2(e)>=0, "negative radius")
    b=bits(e)
    if a["mode"]=="collision":
        fields(a,"challenge mode epsilon left right axis")
        u,v=phase_pair(a["left"]),phase_pair(a["right"])
        r=a["axis"]
        require(u!=v and type(r) is int and 0<=r<4, "distinct pairs and axis 0..3 required")
        conflict=conflicts(u,v,e,r)
        equal=color(u,b)==color(v,b)
        return {"verdict":BREAK if conflict and equal else HOLD, "bits":b,
                "ambiguous_reading":conflict,"same_code":equal}
    fields(a,"challenge mode epsilon width words")
    w=a["width"]; words=a["words"]
    require(type(w) is int and 0<=w<b, "proposed width must improve published bound")
    require(type(words) is list and len(words)==64 and all(type(x) is int and 0<=x<2**w for x in words),
            "one bounded integer word for each ordered pair")
    mapping=dict(zip(PAIRS,words,strict=True))
    witness=next((edge for edge in sorted(conflict_graph(e)) if mapping[edge[0]]==mapping[edge[1]]),None)
    return {"verdict":HOLD if witness else BREAK, "published_bits":b,"proposed_bits":w,
            "collision":witness}


def rta_replay():
    frozen=read(HERE/"rta_frozen_levels.json")
    results=[]
    for e,row in zip(LEVELS,frozen["levels"],strict=True):
        ee=tuple(F(x) for x in row["epsilon_a_b"])
        g=conflict_graph(e); b=bits(e); c=clique(b)
        colors=[color(u,b) for u in PAIRS]
        require(e==ee and b==row["bits"] and len(g)==row["conflicts"] and
                len(c)==row["clique_size"] and colors==row["color_table"], "source RTA replay mismatch")
        require(all(color(u,b)!=color(v,b) for u,v in g),"color collision")
        require(all(tuple(sorted((u,v))) in g for u,v in combinations(c,2)),"invalid lower clique")
        require(2**(b-1)<len(c)<=2**b,"incorrect lower bound")
        results.append({"epsilon":e,"bits":b,"edges":len(g),"clique":len(c)})
    return {"levels":results,"pair_comparisons":7*2016}


def verified_upstream(root, temp):
    manifest=read(HERE/"iel_source_manifest.json")
    for path,sha in manifest["sha256"].items():
        data=(Path(root)/path).read_bytes()
        require(hashlib.sha256(data).hexdigest()==sha,"pinned IEL source mismatch: "+path)
        dest=Path(temp)/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    sys.path.insert(0,temp)
    from covariant import application_gate
    require(Path(application_gate.__file__).resolve()==Path(temp)/"covariant/application_gate.py",
            "unexpected imported source")
    return application_gate


def evaluate(a,upstream=None):
    require(type(a) is dict and type(a.get("challenge")) is str,"missing challenge identifier")
    c=a["challenge"]
    if c=="IEL-01": return iel(a,upstream)
    if c=="EMK-02": return emk(a)
    if c=="RH-03": return rh(a)
    if c=="RTA-04": return rta(a)
    raise ValueError("unknown challenge")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("submission",nargs="?")
    p.add_argument("--iel-root",help="trusted checkout of pinned source (hashes checked before importing)")
    p.add_argument("--replay-rta",action="store_true")
    args=p.parse_args()
    require(bool(args.submission)!=args.replay_rta,"select submission or --replay-rta")
    try:
        with tempfile.TemporaryDirectory() as d:
            upstream=verified_upstream(args.iel_root,d) if args.iel_root else None
            out=rta_replay() if args.replay_rta else evaluate(read(args.submission),upstream)
        print(json.dumps(wire(out),sort_keys=True,indent=2))
        return 1 if out.get("verdict") in (BREAK,"PINNED_IMPLEMENTATION_DEFECT") else 0
    except (ValueError,ZeroDivisionError,KeyError,TypeError,FileNotFoundError,OverflowError,UnicodeError,RecursionError) as e:
        print(json.dumps({"verdict":"INVALID","reason":str(e)}))
        return 2


if __name__=="__main__":
    sys.exit(main())
