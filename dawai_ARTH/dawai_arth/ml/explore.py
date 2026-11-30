"""Exploration only: fit NB on a GROUPED train split, pick temperature/threshold on the grouped validation split."""
import json, math, random, collections, sys
from nb import feats

rows = [json.loads(l) for l in open("data/intents.jsonl", encoding="utf-8")]
bases = sorted({r["base"] for r in rows}); random.Random(3).shuffle(bases)
val_b = set(bases[: len(bases) // 5])
train = [r for r in rows if r["base"] not in val_b]; val = [r for r in rows if r["base"] in val_b]
classes = sorted({r["intent"] for r in rows}); ci = {c: i for i, c in enumerate(classes)}
ALPHA = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5

def fit(train):
    cnt = [collections.Counter() for _ in classes]; docs = [0]*len(classes); vocab = set()
    for r in train:
        k = ci[r["intent"]]; docs[k] += 1
        for f in feats(r["text"]): cnt[k][f] += 1; vocab.add(f)
    V = len(vocab); tot = [sum(c.values()) for c in cnt]
    prior = [math.log(d/len(train)) for d in docs]
    table = {f: [math.log((cnt[k][f]+ALPHA)/(tot[k]+ALPHA*V)) for k in range(len(classes))] for f in vocab}
    return prior, table

def proba(model, text, T):
    prior, table = model; acc = [0.0]*len(classes); n = 0
    for f in feats(text):
        row = table.get(f)
        if row is None: continue
        n += 1
        for k in range(len(classes)): acc[k] += row[k]
    if n == 0: return None
    s = [prior[k] + acc[k]/T for k in range(len(classes))]; m = max(s); e = [math.exp(x-m) for x in s]; t = sum(e)
    return [x/t for x in e]

def evaluate(model, data, T, thr):
    ok = 0; fe = 0; neg = 0
    for r in data:
        p = proba(model, r["text"], T)
        pred = "UNKNOWN" if p is None or max(p) < thr else classes[p.index(max(p))]
        ok += pred == r["intent"]
        if r["intent"] != "EMERGENCY":
            neg += 1; fe += pred == "EMERGENCY"
    return ok/len(data), fe, neg

model = fit(train)
dev = [json.loads(l) for l in open("eval/eval_set.jsonl", encoding="utf-8")]
print(f"train {len(train)} rows / val {len(val)} rows (split by base phrase)  alpha={ALPHA}")
print(" T    thr | val_acc  val_falseEMG | dev_acc(core)  dev_adv  dev_falseEMG")
for T in (1, 2, 3, 5, 8, 12):
    for thr in (0.5, 0.6, 0.7):
        va, vfe, vn = evaluate(model, val, T, thr)
        core = [r for r in dev if r["group"] == "core"]; adv = [r for r in dev if r["group"] == "adversarial"]
        da, dfe, dn = evaluate(model, dev, T, thr)
        ca = evaluate(model, core, T, thr)[0]; aa = evaluate(model, adv, T, thr)[0]
        print(f"{T:>3} {thr:>5} | {va:.3f}   {vfe:>3}/{vn}     | {ca:.3f}        {aa:.3f}   {dfe}/{dn}")
