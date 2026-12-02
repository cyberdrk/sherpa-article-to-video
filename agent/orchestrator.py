"""Runs the stages in order and owns recovery: repair, fall back, rewind, diagnose, hold.

No stage calls another stage. Only this file decides order. It may never edit a rule:
the rules files are fingerprinted at the start and checked at the end.
"""
from __future__ import annotations
import importlib, json, os, subprocess, time, traceback

from .core import Hold, RunContext, StageFailed, rules_fingerprint, val
from .llm import HandoffPending

ORDER = ["01_fetch", "02_structure", "03_route", "04_extract", "05_plan", "06_screenplay", "07_verify",
         "08_storyboard", "08b_capture", "08c_imagery", "09_voice", "10_render", "11_master",
         "12_package", "13_library"]
TEXT_ONLY = ORDER[:ORDER.index("08_storyboard") + 1]   # --until storyboard: screenplay + storyboard, no media

NETWORK_HINTS = ("timed out", "timeout", "connection", "temporarily", "429", "502", "503", "504", "rate limit")


def _stage(name):
    return importlib.import_module(f"agent.{name}.run")


def classify(exc: BaseException) -> str:
    msg = f"{type(exc).__name__}: {exc}".lower()
    if any(h in msg for h in NETWORK_HINTS):
        return "network"
    if "json" in msg or "schema" in msg or "validation" in msg:
        return "schema"
    if "not found" in msg or "no such file" in msg or "404" in msg:
        return "input"
    return "bug"


def run(url: str, until: str | None = None, stack: str | None = None, model_mode: str | None = None,
        run_id: str | None = None) -> RunContext:
    ctx = RunContext.new(url, stack=stack, model_mode=model_mode, run_id=run_id)
    log = ctx.log
    rules = rules_fingerprint()
    rec = ctx.brief["recovery"]
    max_rewinds, max_minutes = val(rec["rewinds_per_run"]), val(rec["run_minutes_max"])
    log.emit("orchestrator", "run_start", f"Starting a run on {ctx.slug}.",
             {"url": url, "stack": ctx.stack, "model_mode": ctx.model_mode, "rules": rules})
    order = ORDER if not until else ORDER[:ORDER.index(until) + 1]
    i, rewinds, t0 = 0, 0, time.time()
    try:
        while i < len(order):
            name = order[i]
            if (time.time() - t0) / 60 > max_minutes:
                raise Hold(f"The run passed its {max_minutes}-minute budget.")
            mod = _stage(name)
            log.emit(name, "stage_start", getattr(mod, "START", f"Starting {name}."))
            try:
                mod.run(ctx)
                log.emit(name, "stage_end", f"{name} done.", {"cost_so_far": ctx.total_cost()})
                i += 1
            except StageFailed as f:
                if name == "07_verify" and f.scenes and not f.rewind_to:
                    _repair_loop(ctx, f)          # rewrites only failing scenes, re-verifies
                    i += 1
                elif f.rewind_to:
                    rewinds += 1
                    if rewinds > max_rewinds:
                        raise Hold(f"Rewound {rewinds - 1} times already; holding. Last reason: {f}")
                    log.emit(name, "rewind", f"{f} Going back to {f.rewind_to}.",
                             {"to": f.rewind_to, **f.detail})
                    ctx.state.setdefault("rewind_notes", {})[f.rewind_to] = {"from": name, "reason": str(f), **f.detail}
                    i = order.index(f.rewind_to)
                else:
                    raise Hold(str(f))
            except (Hold, KeyboardInterrupt, HandoffPending):
                raise
            except Exception as e:  # diagnose: classify, apply an allowed fix, retry once
                kind = classify(e)
                tries = ctx.state.setdefault("crash_retries", {}).get(name, 0)
                log.emit(name, "fallback", f"{name} crashed ({kind}). " +
                         ("Retrying once." if tries == 0 and kind in ("network", "schema") else "Cannot fix automatically."),
                         {"kind": kind, "error": f"{type(e).__name__}: {e}"[:500],
                          "trace": traceback.format_exc()[-1500:]})
                if tries == 0 and kind in ("network", "schema"):
                    ctx.state["crash_retries"][name] = 1
                    time.sleep(3 if kind == "network" else 0)
                    continue
                raise Hold(f"{name} failed: {type(e).__name__}: {e}")
        if rules_fingerprint() != rules:
            raise Hold("The rules files changed during the run, so the run is invalid.")
        log.emit("orchestrator", "run_end", f"Finished {ctx.slug}: ${ctx.total_cost():.2f}, "
                 f"{ctx.state.get('repairs', 0)} repairs, {rewinds} rewinds.",
                 {"status": "done", "cost_usd": ctx.total_cost(), "repairs": ctx.state.get("repairs", 0),
                  "rewinds": rewinds})
        _write_status(ctx, "done")
    except HandoffPending as hp:
        log.emit("orchestrator", "decision", f"Paused: {hp} Re-run with the same run id once it is answered.",
                 {"handoff_dir": str(ctx.run_dir / 'handoff')})
        _write_status(ctx, "waiting_handoff", str(hp))
    except Hold as h:
        log.emit("orchestrator", "hold", f"Holding this article: {h}", {"reason": str(h)})
        _write_status(ctx, "held", str(h))
        _open_issue(ctx, str(h))
    return ctx


def _repair_loop(ctx: RunContext, failure: StageFailed):
    writer, verifier = _stage("06_screenplay"), _stage("07_verify")
    limit = val(ctx.brief["recovery"]["repairs_per_scene"])
    f = failure
    for attempt in range(1, limit + 1):
        ctx.state["repairs"] = ctx.state.get("repairs", 0) + 1
        ctx.log.emit("06_screenplay", "repair",
                     f"Rewriting scene(s) {', '.join(map(str, f.scenes))}, attempt {attempt} of {limit}.",
                     {"scenes": f.scenes, "problems": f.detail.get("problems", [])[:12]})
        writer.repair(ctx, f.scenes, f.detail.get("problems", []))
        try:
            verifier.run(ctx)
            return
        except StageFailed as again:
            f = again
    raise Hold(f"Scene(s) {f.scenes} still fail after {limit} repairs: {f}")


def _write_status(ctx: RunContext, status: str, reason: str = ""):
    (ctx.run_dir / "status.json").write_text(json.dumps(
        {"run": ctx.run_id, "url": ctx.url, "status": status, "reason": reason,
         "cost_usd": ctx.total_cost(), "stack": ctx.stack, "model_mode": ctx.model_mode}, indent=2))


def _open_issue(ctx: RunContext, reason: str):
    """A held article gets a named owner outside the pipeline."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    owner = val(ctx.brief.get("owner_content", "")) or ""
    body = f"Run `{ctx.run_id}` on {ctx.url} was held.\n\nReason: {reason}\n\nSee runs/{ctx.run_id}/events.jsonl."
    cmd = ["gh", "issue", "create", "--title", f"Held: {ctx.slug}", "--body", body, "--label", "held"]
    if owner and "/" not in owner and "-" not in owner[:1]:
        cmd += ["--assignee", owner]
    subprocess.run(cmd, check=False)
