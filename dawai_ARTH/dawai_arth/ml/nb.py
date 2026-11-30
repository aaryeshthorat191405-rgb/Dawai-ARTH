"""Python mirror of IntentClassifier.kt (features + scoring MUST match the Kotlin file)."""
import json, math, re

SPLIT = re.compile(r"[\s\.,!?;:।\"'()\-]+")


def feats(text):
    out = []
    for w in SPLIT.split(text.lower()):
        if not w:
            continue
        out.append("w:" + w)
        p = "^" + w + "$"
        for i in range(len(p) - 2):
            out.append("c:" + p[i:i + 3])
    return out


class Model:
    def __init__(self, path):
        m = json.load(open(path, encoding="utf-8"))
        self.classes, self.prior, self.table = m["classes"], m["logPrior"], m["features"]
        self.temp = float(m.get("temp", 1.0))   # likelihood temperature (calibration); 1.0 = plain Naive Bayes

    def proba(self, text):
        s = list(self.prior)
        acc = [0.0] * len(s)
        n = 0
        for f in feats(text):
            row = self.table.get(f)
            if row is None:
                continue
            n += 1
            for k in range(len(s)):
                acc[k] += row[k]
        if n == 0:
            return None
        s = [s[k] + acc[k] / self.temp for k in range(len(s))]
        mx = max(s)
        e = [math.exp(x - mx) for x in s]
        t = sum(e)
        return [x / t for x in e]

    def predict(self, text, thr=0.5):
        p = self.proba(text)
        if p is None:
            return "UNKNOWN", 0.0
        k = p.index(max(p))
        return (self.classes[k], p[k]) if p[k] >= thr else ("UNKNOWN", p[k])
