import argparse
import json
from collections import defaultdict

from app.detectors.injection import injection_score
from app.detectors.merge import merge_entities
from app.detectors.rules import detect_all


def predict_rules(text):
    return merge_entities(detect_all(text)), injection_score(text)


VARIANTS = {"rules": predict_rules}


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def overlaps(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"]


def score(gold, pred, mode, counts):                    # counts[type] = [tp, fp, fn]
    if mode == "strict":
        g = {(e["type"], e["start"], e["end"]) for e in gold}
        p = {(e["type"], e["start"], e["end"]) for e in pred}
        for t, _, _ in g & p: counts[t][0] += 1
        for t, _, _ in p - g: counts[t][1] += 1
        for t, _, _ in g - p: counts[t][2] += 1
    else:
        for ge in gold:
            hit = any(pe["type"] == ge["type"] and overlaps(pe, ge) for pe in pred)
            counts[ge["type"]][0 if hit else 2] += 1
        for pe in pred:
            if not any(ge["type"] == pe["type"] and overlaps(pe, ge) for ge in gold):
                counts[pe["type"]][1] += 1


def report(counts, title):
    print(f"\n== {title} ==")
    tot = [0, 0, 0]
    for t in sorted(counts):
        p, r, f = prf(*counts[t])
        print(f"{t:12s} P={p:.3f} R={r:.3f} F1={f:.3f}  (tp/fp/fn={counts[t]})")
        tot = [a + b for a, b in zip(tot, counts[t])]
    p, r, f = prf(*tot)
    print(f"{'MICRO':12s} P={p:.3f} R={r:.3f} F1={f:.3f}")
    return {"precision": p, "recall": r, "f1": f}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="eval/custom_set_v1.jsonl")
    ap.add_argument("--variant", default="rules", choices=VARIANTS)
    ap.add_argument("--block", type=float, default=0.90)
    a = ap.parse_args()
    predict = VARIANTS[a.variant]

    strict, relaxed = defaultdict(lambda: [0, 0, 0]), defaultdict(lambda: [0, 0, 0])
    tp = fp = fn = tn = 0
    for line in open(a.data, encoding="utf-8"):
        s = json.loads(line)
        ents, inj = predict(s["text"])
        pred = [e.model_dump() for e in ents]
        score(s["entities"], pred, "strict", strict)
        score(s["entities"], pred, "relaxed", relaxed)
        flagged = inj >= a.block
        tp += flagged and s["injection"]; fp += flagged and not s["injection"]
        fn += (not flagged) and s["injection"]; tn += (not flagged) and not s["injection"]

    out = {"strict": report(strict, "ENTITIES (strict)"), "relaxed": report(relaxed, "ENTITIES (relaxed)")}
    p, r, _ = prf(tp, fp, fn)
    fpr = fp / (fp + tn) if fp + tn else 0.0
    print(f"\n== INJECTION @ {a.block} ==\nprecision={p:.3f} recall={r:.3f} FPR={fpr:.3f}  (tp={tp} fp={fp} fn={fn} tn={tn})")
    out["injection"] = {"precision": p, "recall": r, "fpr": fpr}
    json.dump(out, open(f"eval/results_{a.variant}.json", "w"), indent=2)


if __name__ == "__main__":
    main()