"""Train the on-device intent model (multinomial Naive Bayes + likelihood temperature, pure Python).

v2 changes vs v0.1
  * validation split is by BASE PHRASE, so noisy copies of one phrase never sit in both train and test
    (v0.1 reported ~99% because of that leak; honest grouped accuracy is far lower, see eval_report.md)
  * likelihood temperature TEMP (chosen on the grouped validation split) tames over-confident probabilities
  * final model is fitted on ALL data

Features (MUST match IntentClassifier.kt):  "w:"+word  and  "c:"+every char trigram of "^word$".
Output: ../app/src/main/assets/intent_model.json   (keys: classes, logPrior, features, temp)
"""
import json, math, random, collections
from nb import feats

ALPHA = 0.5
TEMP = 3.0      # chosen by explore.py on the grouped validation split
THR = 0.5


def fit(rows, classes):
    ci = {c: i for i, c in enumerate(classes)}
    cnt = [collections.Counter() for _ in classes]
    docs = [0] * len(classes)
    vocab = set()
    for r in rows:
        k = ci[r["intent"]]
        docs[k] += 1
        for f in feats(r["text"]):
            cnt[k][f] += 1
            vocab.add(f)
    V = len(vocab)
    tot = [sum(c.values()) for c in cnt]
    prior = [math.log(d / len(rows)) for d in docs]
    table = {f: [round(math.log((cnt[k][f] + ALPHA) / (tot[k] + ALPHA * V)), 4) for k in range(len(classes))] for f in vocab}
    return {"classes": classes, "logPrior": [round(x, 4) for x in prior], "features": table, "temp": TEMP}


def predict(model, text, thr=THR):
    s = list(model["logPrior"]); acc = [0.0] * len(s); n = 0
    for f in feats(text):
        row = model["features"].get(f)
        if row is None:
            continue
        n += 1
        for k in range(len(s)):
            acc[k] += row[k]
    if n == 0:
        return "UNKNOWN"
    s = [s[k] + acc[k] / model["temp"] for k in range(len(s))]
    m = max(s); e = [math.exp(x - m) for x in s]; t = sum(e)
    p = [x / t for x in e]; k = p.index(max(p))
    return model["classes"][k] if p[k] >= thr else "UNKNOWN"


def main():
    rows = [json.loads(l) for l in open("data/intents.jsonl", encoding="utf-8")]
    classes = sorted({r["intent"] for r in rows})

    bases = sorted({r["base"] for r in rows}); random.Random(3).shuffle(bases)
    val_b = set(bases[: len(bases) // 5])
    tr = [r for r in rows if r["base"] not in val_b]; va = [r for r in rows if r["base"] in val_b]
    m = fit(tr, classes)
    ok = sum(predict(m, r["text"]) == r["intent"] for r in va)
    print(f"grouped-validation accuracy: {ok}/{len(va)} = {ok / len(va):.3f}  (unseen base phrases; train={len(tr)})")
    per = collections.defaultdict(lambda: [0, 0])
    for r in va:
        per[r["lang"]][1] += 1; per[r["lang"]][0] += predict(m, r["text"]) == r["intent"]
    print("  per language:", {l: f"{a}/{b}" for l, (a, b) in sorted(per.items())})

    model = fit(rows, classes)
    out = "../app/src/main/assets/intent_model.json"
    json.dump(model, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("wrote", out, f"({len(model['features'])} features, temp={TEMP})")
    print("next: python3 evaluate.py            # dev set\n      python3 evaluate.py --blind    # blind set (report only)")


if __name__ == "__main__":
    main()
