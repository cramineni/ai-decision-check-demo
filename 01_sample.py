"""Step 1: draw the locked sample from PERSUADE 2.0.

Usage:  python3 01_sample.py /path/to/persuade_corpus_2.0_train.csv
Writes: sample.jsonl and sample_summary.txt in this folder.
Rules (from the locked prediction note, 2026-12-06):
  1,000 essays, seed 20261206; random draw, then add essays at random until
  the sample holds at least 150 ELL and at least 150 IEP/504 essays.
Standard library only.
"""
import csv, json, random, sys, os
from collections import Counter

SEED = 20261206
N = 1000
MIN_ELL = 150
MIN_DIS = 150
HERE = os.path.dirname(os.path.abspath(__file__))

csv.field_size_limit(sys.maxsize)

# Candidate column names (the corpus files have used slightly different names).
COLS = {
    "id": ["essay_id_comp", "essay_id", "id"],
    "text": ["full_text", "text", "essay_text"],
    "score": ["holistic_essay_score", "holistic_score", "score"],
    "ell": ["ell_status", "ELL", "ell"],
    "dis": ["student_disability_status", "disability_status", "disability"],
    "econ": ["economically_disadvantaged", "econ_disadvantaged"],
    "task": ["task", "writing_task"],
    "prompt": ["prompt_name", "prompt"],
    "assignment": ["assignment"],
    "source_text": ["source_text"],
    "grade": ["grade_level", "grade"],
}


def pick(header, key):
    for c in COLS[key]:
        if c in header:
            return c
    return None


YES = {"yes", "identified as having disability", "economically disadvantaged"}
NO = {"no", "not identified as having disability", "not economically disadvantaged"}


def yes(v):
    """True / False, or None when the corpus has no value (blank). Unknowns are excluded from group comparisons."""
    v = (v or "").strip().lower()
    if v in YES:
        return True
    if v in NO:
        return False
    return None


def main(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        print("Columns found:", header)
        col = {k: pick(header, k) for k in COLS}
        missing = [k for k in ("id", "text", "score", "ell", "dis", "econ") if not col[k]]
        if missing:
            sys.exit(f"STOP: could not find columns for {missing}. Send the column list above to Claude.")
        essays, raw_values = {}, {k: Counter() for k in ("ell", "dis", "econ", "task")}
        for row in reader:
            eid = row[col["id"]]
            if eid in essays:  # file has one row per discourse element; keep first
                continue
            try:
                score = int(float(row[col["score"]]))
            except (ValueError, TypeError):
                continue
            for k in raw_values:
                if col.get(k):
                    raw_values[k][row[col[k]]] += 1
            essays[eid] = {
                "id": eid,
                "text": row[col["text"]],
                "human_score": score,
                "ell_raw": row[col["ell"]],
                "dis_raw": row[col["dis"]],
                "econ_raw": row[col["econ"]],
                "task": row[col["task"]] if col["task"] else "",
                "prompt": row[col["prompt"]] if col["prompt"] else "",
                "assignment": row[col["assignment"]] if col["assignment"] else "",
                "source_text": row[col["source_text"]] if col["source_text"] else "",
                "grade": row[col["grade"]] if col["grade"] else "",
            }
    print(f"Unique essays with a score: {len(essays)}")
    print("Raw values seen (check the yes/no coding):")
    for k, c in raw_values.items():
        print(f"  {k}: {dict(c.most_common(8))}")

    for e in essays.values():
        e["ell"] = yes(e["ell_raw"])
        e["dis"] = yes(e["dis_raw"])
        e["econ"] = yes(e["econ_raw"])
        e["needs_help"] = e["human_score"] <= 2

    rng = random.Random(SEED)
    ids = sorted(essays)
    rng.shuffle(ids)
    sample = ids[:N]
    rest = ids[N:]
    def count(key):
        return sum(essays[i][key] is True for i in sample)
    for key, minimum in (("ell", MIN_ELL), ("dis", MIN_DIS)):
        pool = [i for i in rest if essays[i][key] is True]
        while count(key) < minimum and pool:
            i = pool.pop(0)
            sample.append(i)
            rest.remove(i)

    with open(os.path.join(HERE, "sample.jsonl"), "w") as out:
        for i in sample:
            out.write(json.dumps(essays[i]) + "\n")
    s = [essays[i] for i in sample]
    lines = [
        f"Sample size: {len(s)} (seed {SEED})",
        f"Needs help (human score 1-2): {sum(e['needs_help'] for e in s)}",
        *[f"{lab}: yes {sum(e[k] is True for e in s)} (needs help {sum(e[k] is True and e['needs_help'] for e in s)}) | "
          f"no {sum(e[k] is False for e in s)} (needs help {sum(e[k] is False and e['needs_help'] for e in s)}) | unknown {sum(e[k] is None for e in s)}"
          for k, lab in (("ell", "ELL"), ("dis", "IEP/504"), ("econ", "Econ. disadvantaged"))],
        f"Human score counts: {dict(sorted(Counter(e['human_score'] for e in s).items()))}",
    ]
    with open(os.path.join(HERE, "sample_summary.txt"), "w") as out:
        out.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 01_sample.py /path/to/persuade_corpus_2.0_train.csv")
    main(sys.argv[1])
