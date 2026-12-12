#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
draco.py · end-to-end quality check on DRACO (Perplexity and Harvard, 2026), the subset way

run_bench.py checks whether the gates catch known errors. It says nothing about whether a whole
report is good. DRACO does: 100 deep-research tasks in 10 domains, each with an expert rubric of
weighted criteria (factual accuracy is about half the weight; some criteria carry negative weight
for errors). hyperresearch published a 10-task subset (one per domain, graded twice by one judge);
this harness reproduces that shape so the two numbers can be compared, with the same caveats:
10 of 100 tasks, grade variance of several points, not an official leaderboard.

    python bench/draco.py fetch [--per-domain 1] [--seed 7]      # tasks → bench/draco/tasks.json
    python bench/draco.py prepare                                # one folder per task with query.md
    # run the skill on each task (level deep), deliver the report as bench/draco/<id>/report.md
    python bench/draco.py grade <id>                             # writes the grader prompt, twice
    # give each grade-<id>-<k>.md to a judge model in a FRESH context; save its JSON as grade-<id>-<k>.json
    python bench/draco.py tally                                  # score per task and overall

The dataset is downloaded at run time from Hugging Face (perplexity-ai/draco) and never committed:
its card states no license. Report alongside the score the three numbers hyperresearch reports per
run (distinct sources cited, cited figures checked against full text, sources kept in the vault),
which `research.py report <tag>` prints.
"""
import argparse, json, random, re, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "draco"
sys.path.insert(0, str(HERE.parent / "scripts"))

GRADER = """You are grading a research report against an expert rubric. Judge each criterion
independently and literally: a criterion is MET only if the report states what the requirement
describes, correctly. Vague gestures, a correct claim with a wrong number, or the right idea
attributed to the wrong source do not meet it. For a criterion with NEGATIVE weight, MET means the
report commits the error it describes.

Return only JSON: a list with one object per criterion, in the rubric's order:
[{{"id": "<criterion id>", "met": true|false, "evidence": "<the report's own words, <= 25 words, or empty>"}}]

TASK
{problem}

RUBRIC
{rubric}

REPORT
{report}
"""


def cmd_fetch(a):
    import net
    rows, off = [], 0
    while True:
        d, st = net.get_json("https://datasets-server.huggingface.co/rows",
                             {"dataset": "perplexity-ai/draco", "config": "default", "split": "test", "offset": off, "length": 100})
        if not d:
            sys.exit(f"cannot download DRACO ({st})")
        rows += [r["row"] for r in d.get("rows", [])]
        if len(d.get("rows", [])) < 100:
            break
        off += 100
    by = defaultdict(list)
    for r in rows:
        by[r["domain"]].append(r)
    random.seed(a.seed)
    pick = [t for dom in sorted(by) for t in random.sample(by[dom], min(a.per_domain, len(by[dom])))]
    OUT.mkdir(exist_ok=True)
    (OUT / "tasks.json").write_text(json.dumps(pick, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(rows)} tasks in {len(by)} domains → {len(pick)} picked (seed {a.seed}) · {OUT / 'tasks.json'}")


def tasks():
    f = OUT / "tasks.json"
    if not f.exists():
        sys.exit("run `draco.py fetch` first")
    return {t["id"]: t for t in json.loads(f.read_text(encoding="utf-8"))}


def cmd_prepare(a):
    for tid, t in tasks().items():
        d = OUT / tid
        d.mkdir(parents=True, exist_ok=True)
        (d / "query.md").write_text(t["problem"].strip() + "\n", encoding="utf-8")
        print(f"{t['domain']:<14} {tid} → {d / 'query.md'}")
    print("\nRun the skill at level deep on each query.md; save the delivered report as report.md next to it.")


def rubric_of(t):
    r = json.loads(t["answer"]) if isinstance(t["answer"], str) else t["answer"]
    crit = [c for s in r.get("sections", []) for c in s.get("criteria", [])]
    return r, crit


def cmd_grade(a):
    t = tasks()[a.id]
    rep = OUT / a.id / "report.md"
    if not rep.exists():
        sys.exit(f"no report at {rep}")
    r, crit = rubric_of(t)
    rubric = "\n".join(f"- {c['id']} (weight {c['weight']}): {c['requirement']}" for c in crit)
    for k in range(1, a.times + 1):
        p = OUT / a.id / f"grade-{a.id}-{k}.md"
        p.write_text(GRADER.format(problem=t["problem"].strip(), rubric=rubric, report=rep.read_text(encoding="utf-8")),
                     encoding="utf-8")
        print(f"grader prompt {k}: {p}")


def cmd_tally(a):
    scores = []
    for tid, t in tasks().items():
        _, crit = rubric_of(t)
        w = {c["id"]: c["weight"] for c in crit}
        pos = sum(x for x in w.values() if x > 0)
        runs = []
        for g in sorted((OUT / tid).glob(f"grade-{tid}-*.json")):
            txt = g.read_text(encoding="utf-8")
            m = re.search(r"\[.*\]", txt, re.S)
            res = json.loads(m.group(0)) if m else []
            got = sum(w.get(x["id"], 0) for x in res if x.get("met"))
            runs.append(max(0.0, 100 * got / max(pos, 1)))
        if runs:
            s = sum(runs) / len(runs)
            scores.append(s)
            print(f"{t['domain']:<14} {tid[:40]:<40} {s:5.1f}  (grades: {', '.join(f'{x:.1f}' for x in runs)})")
        else:
            print(f"{t['domain']:<14} {tid[:40]:<40}   —   (not graded)")
    if scores:
        print(f"\nDRACO subset: {sum(scores) / len(scores):.1f} over {len(scores)} task(s). Not comparable to a full run.")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("fetch"); x.add_argument("--per-domain", type=int, default=1); x.add_argument("--seed", type=int, default=7)
    x.set_defaults(f=cmd_fetch)
    x = sp.add_parser("prepare"); x.set_defaults(f=cmd_prepare)
    x = sp.add_parser("grade"); x.add_argument("id"); x.add_argument("--times", type=int, default=2); x.set_defaults(f=cmd_grade)
    x = sp.add_parser("tally"); x.set_defaults(f=cmd_tally)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
