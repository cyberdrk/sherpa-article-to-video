"""Layer 3: a small local grounded fact-checker, independent of the writer.

Preferred: MiniCheck (Flan-T5-Large class, ~770M parameters), which matches frontier models on
grounded fact-checking at a fraction of the cost. Fallback: an NLI cross-encoder (nli-deberta-v3-base).
If neither can load (for example, no access to the model host), the layer reports "not run" and the
scorecard says so. It is never silently counted as a pass.
"""
from __future__ import annotations

_MODEL = None


def _load():
    global _MODEL
    if _MODEL is not None:
        return _MODEL
    try:
        from minicheck.minicheck import MiniCheck  # pip install "minicheck @ git+https://github.com/Liyan06/MiniCheck.git"
        _MODEL = ("minicheck", MiniCheck(model_name="flan-t5-large", cache_dir=".cache/minicheck"))
        return _MODEL
    except Exception:
        pass
    try:
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        name = "cross-encoder/nli-deberta-v3-base"
        tok = AutoTokenizer.from_pretrained(name)
        mdl = AutoModelForSequenceClassification.from_pretrained(name)
        _MODEL = ("nli", (tok, mdl))
        return _MODEL
    except Exception:
        _MODEL = ("none", None)
        return _MODEL


def check(pairs: list[tuple[str, str]]) -> dict:
    """pairs: (source passage, claim). Returns {"model", "results": [{"label", "score"}]}."""
    kind, m = _load()
    if kind == "none" or not pairs:
        return {"model": kind, "results": []}
    if kind == "minicheck":
        labels, probs, _, _ = m.score(docs=[p for p, _ in pairs], claims=[c for _, c in pairs])
        return {"model": "minicheck-flan-t5-large",
                "results": [{"label": "follows" if l == 1 else "unsupported", "score": float(p)} for l, p in zip(labels, probs)]}
    import torch
    tok, mdl = m
    out = []
    for prem, hyp in pairs:
        enc = tok(prem[:3000], hyp, return_tensors="pt", truncation=True)
        with torch.no_grad():
            logits = mdl(**enc).logits[0]
        probs = logits.softmax(-1).tolist()
        idx = int(max(range(3), key=lambda i: probs[i]))
        label = ["contradicts", "follows", "neutral"][idx]   # deberta nli label order
        out.append({"label": label, "score": probs[idx]})
    return {"model": "nli-deberta-v3-base", "results": out}
