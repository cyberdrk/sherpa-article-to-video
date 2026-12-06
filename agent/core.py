"""Shared run context: config, paths, cost ledger and asset cache."""
from __future__ import annotations
import hashlib, json, os, re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import yaml

from .events import EventLog

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
RULE_FILES = ["brief.yaml", "thresholds.yaml", "routing.yaml", "canonical_terms.yaml", "style_bible.yaml"]


def load_yaml(name: str) -> dict:
    return yaml.safe_load((CONFIG / name).read_text(encoding="utf-8"))


def val(node):
    """brief.yaml entries are {value: ..., source: ...}; return the value."""
    return node["value"] if isinstance(node, dict) and "value" in node else node


def rules_fingerprint() -> str:
    h = hashlib.sha256()
    for name in RULE_FILES:
        h.update((CONFIG / name).read_bytes())
    return h.hexdigest()[:16]


def slug_from_url(url: str) -> str:
    return url.rstrip("/").split("/")[-1]


def sha(text: str | bytes, n: int = 12) -> str:
    if isinstance(text, str):
        text = text.encode("utf-8")
    return hashlib.sha256(text).hexdigest()[:n]


class StageFailed(Exception):
    """A gate failed. `scenes` names what to repair; `rewind_to` names an earlier stage, if any."""
    def __init__(self, msg: str, scenes: list | None = None, rewind_to: str | None = None, detail: dict | None = None):
        super().__init__(msg)
        self.scenes = scenes or []
        self.rewind_to = rewind_to
        self.detail = detail or {}


class Hold(Exception):
    pass


@dataclass
class RunContext:
    url: str
    run_id: str
    run_dir: Path
    stack: str = "premium"
    model_mode: str = "api"
    brief: dict = field(default_factory=dict)
    thresholds: dict = field(default_factory=dict)
    stacks: dict = field(default_factory=dict)
    prices: dict = field(default_factory=dict)
    log: EventLog | None = None
    cost: list = field(default_factory=list)
    state: dict = field(default_factory=dict)   # per-run scratch: repair notes, rewinds, flags

    @classmethod
    def new(cls, url: str, stack: str | None = None, model_mode: str | None = None, run_id: str | None = None):
        slug = slug_from_url(url)
        rid = run_id or "r_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S") + "_" + slug[:24]
        run_dir = ROOT / "runs" / rid
        run_dir.mkdir(parents=True, exist_ok=True)
        ctx = cls(url=url, run_id=rid, run_dir=run_dir,
                  stack=stack or os.environ.get("STACK", "premium"),
                  model_mode=model_mode or os.environ.get("MODEL_MODE", "api"),
                  brief=load_yaml("brief.yaml"), thresholds=load_yaml("thresholds.yaml"),
                  stacks=load_yaml("stacks.yaml"), prices=load_yaml("prices.yaml"))
        ctx.log = EventLog(run_dir, rid)
        return ctx

    @property
    def slug(self) -> str:
        return slug_from_url(self.url)

    @property
    def tools(self) -> dict:
        return self.stacks[self.stack]

    def stage_dir(self, stage: str) -> Path:
        d = self.run_dir / stage
        d.mkdir(parents=True, exist_ok=True)
        return d

    def read_json(self, stage: str, name: str):
        return json.loads((self.run_dir / stage / name).read_text(encoding="utf-8"))

    def write_json(self, stage: str, name: str, obj) -> Path:
        p = self.stage_dir(stage) / name
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        return p

    # cost ledger -------------------------------------------------------
    def charge(self, stage: str, provider: str, units: float, unit_price: float, what: str, cache_hit=False):
        usd = 0.0 if cache_hit else units * unit_price
        self.cost.append({"stage": stage, "provider": provider, "what": what, "units": units,
                          "unit_price": unit_price, "usd": round(usd, 4), "cache_hit": cache_hit})
        (self.run_dir / "cost.json").write_text(json.dumps(self.cost, indent=2), encoding="utf-8")
        cap = val(self.brief["budget"]["run_cap_usd"])
        if self.total_cost() > cap:
            raise Hold(f"Run cost ${self.total_cost():.2f} passed the cap of ${cap}.")
        return usd

    def total_cost(self) -> float:
        return round(sum(c["usd"] for c in self.cost), 4)


# asset cache ---------------------------------------------------------------
CACHE_DIR = ROOT / ".cache" / "assets"


def cache_key(*parts) -> str:
    return sha(json.dumps(parts, sort_keys=True, ensure_ascii=False), 24)


def cache_get(key: str, suffix: str) -> Path | None:
    p = CACHE_DIR / f"{key}{suffix}"
    return p if p.exists() else None


def cache_put(key: str, suffix: str, data: bytes) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    p = CACHE_DIR / f"{key}{suffix}"
    p.write_bytes(data)
    return p


WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’,.-]*")


def words(text: str) -> list[str]:
    return [w for w in WORD.findall(text or "")]


# Corrections a person writes when sending a cut back, one per line: "Sherpa = SHER-pah".
# Voice fixes change only what is spoken; caption fixes change only the caption text.
FIX_LINE = re.compile(r"^\s*(.{1,60}?)\s*(?:=|->)\s*(.{1,80}?)\s*$")
FIX_MAX_WORDS = (4, 6)   # a fix replaces up to 4 words with up to 6; longer lines are read as comments


def parse_fixes(note: str) -> list[dict]:
    out = []
    for line in (note or "").splitlines():
        m = FIX_LINE.match(line)
        if (m and m.group(1).strip() and m.group(2).strip() and not line.rstrip().endswith("?")
                and len(m.group(1).split()) <= FIX_MAX_WORDS[0] and len(m.group(2).split()) <= FIX_MAX_WORDS[1]):
            out.append({"from": m.group(1).strip().strip("\"'"), "to": m.group(2).strip().strip("\"'")})
    return out


def load_fixes(run_dir: Path, kind: str) -> list[dict]:
    f = Path(run_dir) / "fixes.json"
    return (json.loads(f.read_text()).get(kind) or []) if f.exists() else []


def add_fixes(run_dir: Path, kind: str, fixes: list[dict]) -> None:
    f = Path(run_dir) / "fixes.json"
    data = json.loads(f.read_text()) if f.exists() else {}
    have = {(x["from"].lower(), x["to"]) for x in data.get(kind, [])}
    data[kind] = data.get(kind, []) + [x for x in fixes if (x["from"].lower(), x["to"]) not in have]
    f.write_text(json.dumps(data, indent=2))


def apply_fixes(text: str, fixes: list[dict], counts: dict | None = None) -> str:
    for x in fixes:
        text, n = re.subn(r"(?<!\w)" + re.escape(x["from"]) + r"(?!\w)", x["to"], text, flags=re.I)
        if counts is not None:
            counts[x["from"]] = counts.get(x["from"], 0) + n
    return text


def report_fixes(ctx, stage: str, kind: str, fixes: list[dict], counts: dict) -> None:
    """Log what each fix changed, and warn about a fix that matched nothing."""
    if not fixes:
        return
    used = [f"{k} ({v}x)" for k, v in counts.items() if v]
    unused = [k for k, v in counts.items() if not v]
    if used:
        ctx.log.emit(stage, "decision", f"Applied {kind} fixes: " + ", ".join(used), {"counts": counts})
    if unused:
        ctx.log.emit(stage, "fallback", f"These {kind} fixes matched nothing in the narration: " + ", ".join(unused))
