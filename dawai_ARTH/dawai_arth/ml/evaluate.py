"""Evaluate the shipped on-device model on the independent hand-written set.
usage: python3 evaluate.py [model.json] [--thr 0.5]"""
import json, sys, collections
from nb import Model

path = next((a for a in sys.argv[1:] if a.endswith(".json")), "../app/src/main/assets/intent_model.json")
thr = float(sys.argv[sys.argv.index("--thr") + 1]) if "--thr" in sys.argv else 0.5
m = Model(path)
SET = "eval/blind_set.jsonl" if "--blind" in sys.argv else "eval/eval_set.jsonl"
print("evaluating on", SET)
rows = [json.loads(l) for l in open(SET, encoding="utf-8")]

def run(rows):
    ok, per, conf, errs = 0, collections.defaultdict(lambda: [0, 0]), collections.Counter(), []
    for r in rows:
        p, c = m.predict(r["text"], thr)
        good = p == r["intent"]
        ok += good
        per[r["lang"]][1] += 1; per[r["lang"]][0] += good
        if not good:
            conf[(r["intent"], p)] += 1; errs.append((r["text"], r["intent"], p, round(c, 2)))
    return ok, per, conf, errs

for g in ("core", "adversarial"):
    sub = [r for r in rows if r["group"] == g]
    ok, per, conf, errs = run(sub)
    print(f"\n== {g}: {ok}/{len(sub)} = {ok/len(sub):.3f}   (model={path.split('/')[-1]}, thr={thr})")
    if g == "core":
        print("   per language:", {l: f"{a}/{b}" for l, (a, b) in sorted(per.items())})
    for t, want, got, c in errs:
        print(f"   MISS {want:14s} -> {got:14s} p={c}  {t!r}")

# Safety metric: an utterance that is NOT an emergency but is predicted EMERGENCY would auto-dial 112.
neg = [r for r in rows if r["intent"] != "EMERGENCY"]
fe = [(r["text"], m.predict(r["text"], thr)) for r in neg if m.predict(r["text"], thr)[0] == "EMERGENCY"]
print(f"\nFALSE EMERGENCY (would auto-dial 112): {len(fe)}/{len(neg)}")
for t, (p, c) in fe: print(f"   {t!r} p={c:.2f}")
pos = [r for r in rows if r["intent"] == "EMERGENCY"]
fn = [(r["text"], m.predict(r["text"], thr)) for r in pos if m.predict(r["text"], thr)[0] != "EMERGENCY"]
print(f"MISSED EMERGENCY (model only; keyword gate may still catch): {len(fn)}/{len(pos)}")
for t, (p, c) in fn: print(f"   {t!r} -> {p} p={c:.2f}")
