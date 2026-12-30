"""Synthetic-domain metrics only; no administrative or independent acceptance."""
import numpy as np
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, log_loss)


def temperature_scale(probabilities, temperature):
    logits = np.log(np.clip(probabilities, 1e-12, 1)) / temperature
    logits -= logits.max(axis=1, keepdims=True)
    scaled = np.exp(logits)
    return scaled / scaled.sum(axis=1, keepdims=True)


def report(y, probabilities, classes, abstained=None):
    y = np.asarray(y)
    p = np.asarray(probabilities)
    pred = np.asarray(classes)[p.argmax(axis=1)]
    abstained = np.zeros(len(y), dtype=bool) if abstained is None else np.asarray(abstained)
    retained = ~abstained
    confidence = p.max(axis=1)
    correct = pred == y
    bins, ece = [], 0.0
    for lower, upper in zip(np.arange(0, 1, .1), np.arange(.1, 1.01, .1)):
        mask = (confidence >= lower) & (confidence < upper if upper < .999 else confidence <= 1)
        count = int(mask.sum())
        acc = float(correct[mask].mean()) if count else None
        conf = float(confidence[mask].mean()) if count else None
        if count:
            ece += count / len(y) * abs(acc - conf)
        bins.append({"lower": float(lower), "upper": float(upper), "n": count,
                     "accuracy": acc, "confidence": conf})
    target = np.array([[float(c == label) for c in classes] for label in y])
    return {
        "n": len(y), "accuracy": float(accuracy_score(y, pred)),
        "balancedAccuracy": float(np.mean([np.mean(pred[y == c] == c) for c in sorted(set(y))])),
        "macroF1": float(f1_score(y, pred, labels=classes, average="macro", zero_division=0)),
        "weightedF1": float(f1_score(y, pred, labels=classes, average="weighted", zero_division=0)),
        "perClass": classification_report(y, pred, labels=classes, output_dict=True, zero_division=0),
        "confusionMatrix": confusion_matrix(y, pred, labels=classes).tolist(),
        "classOrder": list(classes), "logLoss": float(log_loss(y, p, labels=classes)),
        "multiclassBrier": float(np.mean(np.sum((p - target) ** 2, axis=1))),
        "ece10": float(ece), "calibrationBins": bins,
        "top2Accuracy": float(np.mean([label in np.asarray(classes)[np.argsort(row)[-2:]] for label, row in zip(y, p)])),
        "abstentionRate": float(abstained.mean()), "retainedCount": int(retained.sum()),
        "retainedAccuracy": float(correct[retained].mean()) if retained.any() else None,
        "coverage": float(retained.mean()),
    }
