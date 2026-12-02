"""Helpers to load versioned prompts and show article blocks to a model."""
from __future__ import annotations
from .core import ROOT


def prompt(name: str, **fmt) -> str:
    text = (ROOT / "prompts" / f"{name}.md").read_text(encoding="utf-8")
    for k, v in fmt.items():
        text = text.replace("{" + k + "}", str(v))
    return text


def blocks_view(ir: dict, ids: list[str] | None = None) -> str:
    out = []
    for b in ir["blocks"]:
        if ids and b["id"] not in ids:
            continue
        flags = ",".join(k for k, v in b["flags"].items() if v)
        extra = f" | caption: {b['caption']}" if b.get("caption") else ""
        out.append(f"[{b['id']} | {b['type']}{' | ' + flags if flags else ''}{extra}]\n{b['text']}")
    return "\n\n".join(out)
