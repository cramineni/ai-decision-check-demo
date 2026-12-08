"""Step 4 (POST HOC — not in the locked plan): the extra checks reported in README.

Usage:  python3 04_post_hoc.py
Reads sample.jsonl (made by 01_sample.py) and scores/*.jsonl. Prints:
  1. Split-half local cut: choose each model's cut on a random half (rule: lowest miss + false-flag rate),
     report miss and false-flag rates on the other half. Seed 20261207.
  2. Same-human-score check: flag rates by group among students with the same human score (2 and 3).
  3. Nesting: are the students one paid model missed a subset of those the other missed?
  4. Run-to-run: the 50-essay re-run of T3a (R3a) against the main T3a run.
Standard library only.
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SC = os.path.join(HERE, "scores")


def load(tier):
    d = {}
    for r in map(json.loads, open(os.path.join(SC, f"scores_{tier}.jsonl"))):
        if r["model_score"] is not None:
            d[r["id"]] = r["model_score"]
    return d


S = {e["id"]: e for e in map(json.loads, open(os.path.join(HERE, "sample.jsonl")))}
need = lambda e: e["human_score"] <= 2
T = {t: load(t) for t in ("T1", "T2", "T3a", "T3b")}


def rates(ids, scores, cut):
    n = [i for i in ids if need(S[i])]
    o = [i for i in ids if not need(S[i])]
    miss = sum(scores[i] > cut for i in n) / len(n)
    ff = sum(scores[i] <= cut for i in o) / len(o)
    return miss, ff


print("1. Split-half local cut (post hoc)")
ids = sorted(S)
rng = random.Random(20261207)
A = set(rng.sample(ids, len(ids) // 2))
B = [i for i in ids if i not in A]
for t, sc in T.items():
    cut = min((2, 3, 4), key=lambda c: sum(rates([i for i in A], sc, c)))
    m, f = rates(B, sc, cut)
    m2, f2 = rates(B, sc, 2)
    print(f"   {t}: cut chosen on half A = <= {cut}; half B miss {100*m:.1f}%, false flags {100*f:.1f}%"
          f"  (default cut <= 2 on half B: miss {100*m2:.1f}%, false flags {100*f2:.1f}%)")

print("2. Same human score, flag rate by group (post hoc; about 50 students per group cell)")
for t in ("T3a", "T3b"):
    for g, lab in (("ell", "English learners"), ("dis", "IEP/504"), ("econ", "Econ. disadvantaged")):
        parts = []
        for hs in (2, 3):
            y = [i for i in S if S[i][g] is True and S[i]["human_score"] == hs]
            n = [i for i in S if S[i][g] is False and S[i]["human_score"] == hs]
            fy = sum(T[t][i] <= 2 for i in y) / len(y)
            fn = sum(T[t][i] <= 2 for i in n) / len(n)
            parts.append(f"human {hs}: {100*fy:.0f}% (n={len(y)}) vs {100*fn:.0f}% (n={len(n)})")
        print(f"   {t} {lab}: " + " | ".join(parts))

print("3. Nesting of misses among students who need help")
nh = [i for i in S if need(S[i])]
ma = {i for i in nh if T["T3a"][i] > 2}
mb = {i for i in nh if T["T3b"][i] > 2}
print(f"   T3a missed {len(ma)}, T3b missed {len(mb)}, both {len(ma & mb)}, only T3a {len(ma - mb)}, only T3b {len(mb - ma)}")
allfour = set.intersection(*[{i for i in nh if T[t][i] > 2} for t in T])
print(f"   missed by all four models: {len(allfour)}; their human scores: "
      f"{sorted({S[i]['human_score'] for i in allfour})}")

print("4. Run-to-run (T3a vs its 50-essay re-run R3a)")
R = load("R3a")
p = [i for i in R if i in T["T3a"]]
print(f"   paired {len(p)}, identical {sum(R[i] == T['T3a'][i] for i in p)}, "
      f"needs-help flag changed {sum((R[i] <= 2) != (T['T3a'][i] <= 2) for i in p)}, "
      f"largest difference {max(abs(R[i] - T['T3a'][i]) for i in p)}")
