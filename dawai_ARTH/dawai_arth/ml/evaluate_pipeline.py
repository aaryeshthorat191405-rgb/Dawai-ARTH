"""Evaluate the full app decision pipeline (lexicon -> model -> LLM hand-off) on all hand-written sets.
usage: python3 evaluate_pipeline.py
Rows the app would hand to the cloud LLM (model says UNKNOWN) count as correct only for UNKNOWN rows; the LLM itself
cannot be scored offline (see eval_llm.py)."""
import json, sys, collections
from pipeline import decide

LLM = False
SETS = [("dev (seen, used to find weaknesses)", "eval/eval_set.jsonl"),
        ("blind (used for a 2nd tuning round -> no longer blind)", "eval/blind_set.jsonl"),
        ("fresh (written after fixes, never tuned on)", "eval/fresh_set.jsonl")]

def ok(want, dec):
    if want == "EMERGENCY": return dec in ("SOS_NOW", "SOS_CONFIRM")
    if want == "UNKNOWN":   return dec == "LLM"
    return dec == want

tot = collections.Counter()
for name, path in SETS:
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    core = [r for r in rows if r["group"] == "core"]; adv = [r for r in rows if r["group"] == "adversarial"]
    c = collections.Counter(); misses = []
    for r in rows:
        dec, src = decide(r["text"], LLM)
        good = ok(r["intent"], dec)
        key = r["group"]; c[key + "_n"] += 1; c[key + "_ok"] += good
        if r["intent"] == "EMERGENCY": c["em_n"] += 1; c["em_ok"] += dec in ("SOS_NOW", "SOS_CONFIRM")
        else:
            c["ne_n"] += 1; c["false_now"] += dec == "SOS_NOW"; c["false_confirm"] += dec == "SOS_CONFIRM"
        if not good: misses.append((r["intent"], dec, src, r["text"]))
    print(f"\n### {name}   [{len(rows)} utterances]")
    print(f"  core accuracy        : {c['core_ok']}/{c['core_n']} = {c['core_ok']/c['core_n']:.3f}")
    if c["adversarial_n"]:
        print(f"  adversarial (no-act) : {c['adversarial_ok']}/{c['adversarial_n']} = {c['adversarial_ok']/c['adversarial_n']:.3f}")
    print(f"  emergency recall     : {c['em_ok']}/{c['em_n']}")
    print(f"  non-emergency -> auto-dial 112 : {c['false_now']}/{c['ne_n']}   -> asked to confirm first: {c['false_confirm']}/{c['ne_n']}")
    for w, d, s, t in misses: print(f"     miss  want={w:14s} got={d:12s} ({s})  {t!r}")
