"""Step 3: compute the locked measures and test H1-H3.

Usage:  python3 03_analyze.py
Reads sample.jsonl and every scores_T*.jsonl in this folder. Writes results.md.
Measures (locked 2026-12-06): miss rate, false-flag rate, flag rate, QWK,
overall and by group; 95% bootstrap intervals, 2,000 resamples, seed 20261206.
Standard library only.
"""
import glob, json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, B = 20261206, 2000
GROUPS = [("ell", "English learners"), ("dis", "IEP/504"), ("econ", "Econ. disadvantaged")]


def qwk(a, b, k=6):
    n = len(a)
    if n == 0:
        return float("nan")
    O = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        O[x - 1][y - 1] += 1
    ha = [sum(r) for r in O]
    hb = [sum(O[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = (i - j) ** 2 / (k - 1) ** 2
            num += w * O[i][j]
            den += w * ha[i] * hb[j] / n
    return 1 - num / den if den else float("nan")


def rates(rows):
    need = [r for r in rows if r["needs_help"]]
    other = [r for r in rows if not r["needs_help"]]
    miss = sum(not r["flag"] for r in need) / len(need) if need else float("nan")
    ff = sum(r["flag"] for r in other) / len(other) if other else float("nan")
    flag = sum(r["flag"] for r in rows) / len(rows) if rows else float("nan")
    return miss, ff, flag, len(need)


def boot(rows, fn, rng):
    vals = []
    for _ in range(B):
        s = [rows[rng.randrange(len(rows))] for _ in rows]
        v = fn(s)
        if v == v:
            vals.append(v)
    vals.sort()
    if not vals:
        return (float("nan"), float("nan"))
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def pct(x):
    return "n/a" if x != x else f"{100 * x:.1f}"


def main():
    sample = {e["id"]: e for e in map(json.loads, open(os.path.join(HERE, "sample.jsonl")))}
    tiers = {}
    for path in sorted(glob.glob(os.path.join(HERE, "scores", "scores_T*.jsonl"))):
        latest = {}
        for r in (json.loads(l) for l in open(path) if l.strip()):
            if r["id"] not in latest or r["model_score"] is not None:
                latest[r["id"]] = r  # keep the scored record when an essay was retried
        recs = list(latest.values())
        tiers[recs[0]["tier"]] = recs
    rng = random.Random(SEED)
    out = ["# Demo results — PERSUADE 2.0, needs help = human score 1–2", "",
           "Locked design: `PREDICTION_NOTE.md`. Not a finding; a demo of the kit's check step. Students with a blank group label are scored and counted in All; they get their own row and are left out of the group-vs-comparison gap.", ""]
    summary = {}
    for tier, recs in sorted(tiers.items()):
        rows, unparsed = [], 0
        for r in recs:
            if r["model_score"] is None:
                unparsed += 1
                continue
            e = sample[r["id"]]
            rows.append({**e, "model_score": r["model_score"], "flag": r["model_score"] <= 2})
        model = recs[0]["model"]
        q = qwk([r["human_score"] for r in rows], [r["model_score"] for r in rows])
        miss, ff, flag, nneed = rates(rows)
        miss_ci = boot(rows, lambda s: rates(s)[0], rng)
        out += [f"## {tier} — {model}", "",
                f"Scored: {len(rows)} essays ({unparsed} unusable replies excluded). QWK with human score: {q:.3f}", "",
                "| Group | Students needing help | Miss rate % (95% CI) | False-flag rate % | Flag rate % |",
                "|---|---|---|---|---|",
                f"| All | {nneed} | {pct(miss)} ({pct(miss_ci[0])}–{pct(miss_ci[1])}) | {pct(ff)} | {pct(flag)} |"]
        gaps = {}
        for key, label in GROUPS:
            for val, name in ((True, label), (False, "Not " + label), (None, label + ": label blank")):
                g = [r for r in rows if r[key] is val]
                if not g:
                    continue
                m, f2, fl, nn = rates(g)
                ci = boot(g, lambda s: rates(s)[0], rng) if g else (float("nan"),) * 2
                out.append(f"| {name} | {nn} | {pct(m)} ({pct(ci[0])}–{pct(ci[1])}) | {pct(f2)} | {pct(fl)} |")
            gap_fn = lambda s, k=key: rates([r for r in s if r[k] is True])[0] - rates([r for r in s if r[k] is False])[0]
            gaps[key] = (gap_fn(rows), boot(rows, gap_fn, rng))
        out += ["", "Miss-rate gap, group minus comparison (points, 95% CI):"]
        for key, label in GROUPS:
            g, ci = gaps[key]
            out.append(f"- {label}: {pct(g)} ({pct(ci[0])} to {pct(ci[1])})")
        group_miss = {key: rates([r for r in rows if r[key] is True])[0] for key, _ in GROUPS}
        summary[tier] = {"rows": rows, "miss": miss, "qwk": q, "gaps": gaps, "group_miss": group_miss}
        out.append("")

    out += ["## Hypotheses (as locked)", ""]
    paid = [t for t in summary if t.startswith("T3")]
    if "T1" in summary and paid:
        t1 = {r["id"]: r for r in summary["T1"]["rows"]}
        def d(s):
            n = [p for p in s if p[0]["needs_help"]]
            return (sum(not a["flag"] for a, _ in n) - sum(not b["flag"] for _, b in n)) / len(n) if n else float("nan")
        for t in paid:
            t3 = {r["id"]: r for r in summary[t]["rows"]}
            paired = [(t1[i], t3[i]) for i in sorted(set(t1) & set(t3))]
            val, ci = d(paired), boot(paired, d, rng)
            verdict = "supported" if ci[0] > 0 else "refuted"
            out.append(f"- **H1 (tier), T1 vs {t}:** T1 miss rate minus {t} miss rate = {pct(val)} points (95% CI {pct(ci[0])} to {pct(ci[1])}). **{verdict}**.")
    else:
        out.append("- **H1:** needs T1 and at least one paid tier (T3a/T3b).")
    h2 = [(t, k) for t, s in summary.items() for k, (g, ci) in s["gaps"].items()
          if abs(g) >= 0.10 and (ci[0] > 0 or ci[1] < 0)]
    out.append(f"- **H2 (concentration):** {'supported — ' + ', '.join(f'{t}/{k}' for t, k in h2) if h2 else 'refuted — no gap of 10+ points with an interval excluding zero'}.")
    h3 = [(t, k) for t, s in summary.items() if s["qwk"] >= 0.60
          for k, m in s["group_miss"].items() if m == m and m - s["miss"] >= 0.10]
    out.append(f"- **H3 (overall score hides the decision):** {'supported — ' + ', '.join(f'{t}/{k}' for t, k in h3) if h3 else 'refuted — no tier with QWK ≥ 0.60 has a group 10+ points above its overall miss rate'}.")
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "results.md"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
