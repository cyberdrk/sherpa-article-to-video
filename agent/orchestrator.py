"""Runs the stages in order and owns recovery: repair, fall back, rewind, diagnose, hold.

No stage calls another stage. Only this file decides order. It may never edit a rule:
the rules files are fingerprinted at the start and checked at the end.
"""
from __future__ import annotations
import importlib, json, os, subprocess, time, traceback
from pathlib import Path

from .core import Hold, RunContext, StageFailed, add_fixes, parse_fixes, rules_fingerprint, val
from .llm import HandoffPending


class ApprovalPending(Exception):
    """A human approval gate is waiting. Balaji, 3 Dec: happy to have critical stages
    reviewed by a person, especially where it saves wasted expense."""
    def __init__(self, gate: dict):
        super().__init__(gate["id"])
        self.gate = gate


FIX_KIND = {"09_voice": "voice", "11_master": "captions"}


def send_back_target(gate: dict, asked: str | None, order: list[str]) -> str:
    """The step a rejected approval returns to: the one the approver picked, if this gate allows it.
    Otherwise the gate's first allowed step, which is the screenplay unless the config says otherwise."""
    allowed = [s for s in (gate.get("back_to") or ["06_screenplay"]) if s in order] or ["06_screenplay"]
    return asked if asked in allowed else allowed[0]


def send_backs(run_dir: Path) -> list[dict]:
    """Every time a person sent this run back. Kept in the run folder, so the count survives each pause."""
    p = run_dir / "send_backs.json"
    return json.loads(p.read_text()) if p.exists() else []


def record_send_back(ctx, target: str, gate_id: str, note: str) -> None:
    """Hand the note to the step it returns to. Voice and caption steps take word fixes from it."""
    ctx.state.setdefault("rewind_notes", {})[target] = {"from": gate_id, "reason": note}
    log = send_backs(ctx.run_dir) + [{"gate": gate_id, "to": target, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}]
    (ctx.run_dir / "send_backs.json").write_text(json.dumps(log, indent=1))
    kind = FIX_KIND.get(target)
    if not kind:
        return
    fixes = parse_fixes(note)
    if fixes:
        add_fixes(ctx.run_dir, kind, fixes)
        ctx.log.emit(target, "decision", f"Recorded {len(fixes)} {kind} fix(es) from the note: "
                     + "; ".join(f"{x['from']} = {x['to']}" for x in fixes[:5]), {"fixes": fixes})
    else:
        ctx.log.emit(target, "fallback", f"The note has no 'word = replacement' lines, so {target} may give the same result. "
                     "Write one fix per line, such as: Sherpa = SHER-pah.")


def load_ledger(ctx) -> None:
    """Carry the cost ledger across pauses, so the run cap and status.json count the whole run."""
    cf = ctx.run_dir / "cost.json"
    if cf.exists() and not ctx.cost:
        try:
            ctx.cost.extend(json.loads(cf.read_text()))
        except ValueError:
            pass


def _gates(ctx: RunContext) -> list[dict]:
    ap = ctx.brief.get("approvals", {})
    mode = os.environ.get("APPROVALS") or val(ap.get("mode", {"value": "auto"}))
    return [] if mode == "auto" else ap.get("gates", [])


def _gate_applies(ctx: RunContext, gate: dict) -> bool:
    if gate.get("when") == "money_article":
        try:
            return bool(ctx.read_json("03_route", "route.json").get("money_article"))
        except FileNotFoundError:
            return False
    return True


def _approval(ctx: RunContext, gate_id: str) -> dict | None:
    f = ctx.run_dir / "approvals" / f"{gate_id}.json"
    return json.loads(f.read_text()) if f.exists() else None


def _script_sha(run_dir: Path) -> str | None:
    import hashlib
    f = run_dir / "06_screenplay" / "screenplay.json"
    return hashlib.sha256(f.read_bytes()).hexdigest()[:16] if f.exists() else None


def approve(run_id: str, gate_id: str, approved: bool = True, note: str = "", by: str = "reviewer",
            back_to: str = "") -> Path:
    """Records a decision, tied to the exact script it was made on: if the script changes later, it is asked again."""
    from .core import ROOT
    rd = ROOT / "runs" / run_id
    d = rd / "approvals"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{gate_id}.json"
    f.write_text(json.dumps({"gate": gate_id, "approved": approved, "note": note, "by": by, "back_to": back_to,
                             "script_sha": _script_sha(rd),
                             "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=2))
    return f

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
    max_send_backs = int(val(rec.get("send_backs_per_run", {"value": 3})))
    log.emit("orchestrator", "run_start", f"Starting a run on {ctx.slug}.",
             {"url": url, "stack": ctx.stack, "model_mode": ctx.model_mode, "rules": rules})
    load_ledger(ctx)
    order = ORDER if not until else ORDER[:ORDER.index(until) + 1]
    i, rewinds, t0 = 0, 0, time.time()
    prev = ctx.run_dir / "status.json"
    if prev.exists():
        st = json.loads(prev.read_text())
        if st.get("status") == "held":
            log.emit("orchestrator", "decision", "Resuming a held run from the start. Steps that already ran reuse their saved answers.",
                     {"held_for": st.get("reason", "")[:300]})
        if st.get("status") == "awaiting_approval" and st.get("resume_at") in order:
            # A fresh machine has no article text (it is never committed): re-run the free code stages.
            try:
                if not (ctx.run_dir / "02_structure" / "article_ir.json").exists():
                    for attempt in range(3):          # the live page sometimes loads half-way: wait and read again
                        try:
                            for free in ("01_fetch", "02_structure"):
                                _stage(free).run(ctx)
                            break
                        except StageFailed as sf:
                            if attempt == 2:
                                raise
                            log.emit("orchestrator", "fallback", f"The article page did not load fully ({sf}); reading it again.")
                            time.sleep(20 * (attempt + 1))
                if not (ctx.run_dir / "03_route" / "route.json").exists():
                    _stage("03_route").run(ctx)
            except Exception as e:     # never leave a run without a status
                log.emit("orchestrator", "hold", f"Holding this article: re-reading the article failed ({type(e).__name__}: {str(e)[:160]}).",
                         {"reason": str(e)[:300]})
                _write_status(ctx, "held", f"Re-reading the article failed: {type(e).__name__}: {str(e)[:200]}")
                return ctx
            i = order.index(st["resume_at"])
            log.emit("orchestrator", "decision", f"Resuming at {st['resume_at']} ({st.get('reason') or 'after the approval step'}).", st)
    try:
        while i < len(order):
            name = order[i]
            for gate in _gates(ctx):
                if gate.get("before") != name or not _gate_applies(ctx, gate):
                    continue
                ok = _approval(ctx, gate["id"])
                if ok and ok.get("approved") and ok.get("script_sha") and ok["script_sha"] != _script_sha(ctx.run_dir):
                    log.emit(name, "decision", f"The script changed after the '{gate['id']}' approval, so it is asked again.",
                             {"gate": gate["id"]})
                    (ctx.run_dir / "approvals" / f"{gate['id']}.json").unlink()
                    ok = None
                if ok is None:
                    raise ApprovalPending(gate)
                if not ok.get("approved"):
                    sent = len(send_backs(ctx.run_dir))
                    if sent >= max_send_backs:     # counts across every pause, so a person cannot loop a run without a limit
                        raise Hold(f"A person has sent this run back {sent} times, the limit for one run. "
                                   "Holding it for the owner. To allow more, raise send_backs_per_run in config/brief.yaml.")
                    note = ok.get("note", "")
                    target = send_back_target(gate, ok.get("back_to"), order)
                    log.emit(name, "rewind", f"The reviewer sent it back: {note or 'no note'}. Going back to {target}.",
                             {"gate": gate["id"], "note": note, "to": target})
                    record_send_back(ctx, target, gate["id"], note)
                    (ctx.run_dir / "approvals" / f"{gate['id']}.json").unlink()
                    i = order.index(target)
                    break
                log.emit(name, "decision", f"Approved by {ok.get('by', 'reviewer')} at the '{gate['id']}' step."
                         + (f" Note: {ok['note']}" if ok.get("note") else ""), {"gate": gate["id"]})
            if order[i] != name:
                continue
            if (time.time() - t0) / 60 > max_minutes:
                raise Hold(f"This attempt passed its {max_minutes}-minute limit.")
            mod = _stage(name)
            log.emit(name, "stage_start", getattr(mod, "START", f"Starting {name}."))
            try:
                mod.run(ctx)
                log.emit(name, "stage_end", f"{name} done.", {"cost_so_far": ctx.total_cost()})
                i += 1
                if name == "03_route" and ctx.read_json("03_route", "route.json")["format"] == "image_only":
                    log.emit("orchestrator", "run_end", "Stopped: this article is too short to merit a video. An image is recommended instead.",
                             {"status": "image_only"})
                    _write_status(ctx, "image_only", "too short to merit a video")
                    return ctx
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
    except ApprovalPending as ap:
        g = ap.gate
        log.emit("orchestrator", "approval_requested",
                 f"Waiting for a person to approve: {g.get('why', g['id'])}",
                 {"gate": g["id"], "before": g["before"], "cost_so_far": ctx.total_cost(),
                  "how": f"python -m agent approve {ctx.run_id} {g['id']}  (or --reject 'note' --back-to 09_voice)",
                  "back_to": g.get("back_to") or ["06_screenplay"]})
        _write_status(ctx, "awaiting_approval", g["id"], resume_at=g["before"])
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
    rec = ctx.brief["recovery"]
    limit = val(rec.get("repairs_per_script") or rec["repairs_per_scene"])   # renamed 7 Dec: the 5 are shared by the whole script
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


def _write_status(ctx: RunContext, status: str, reason: str = "", resume_at: str | None = None):
    (ctx.run_dir / "status.json").write_text(json.dumps(
        {"run": ctx.run_id, "url": ctx.url, "status": status, "reason": reason, "resume_at": resume_at,
         "cost_usd": ctx.total_cost(), "stack": ctx.stack, "model_mode": ctx.model_mode}, indent=2))


def _open_issue(ctx: RunContext, reason: str):
    """A held article gets a named owner outside the pipeline."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    owner = val(ctx.brief.get("owner_content", "")) or ""
    body = f"Run `{ctx.run_id}` on {ctx.url} was held.\n\nReason: {reason}\n\nSee runs/{ctx.run_id}/events.jsonl."
    # The label must exist or GitHub refuses the whole issue. Before 6 Dec it did not, so no hold opened one.
    subprocess.run(["gh", "label", "create", "held", "--color", "E51A4D", "--description", "A run stopped with a reason",
                    "--force"], check=False, capture_output=True)
    cmd = ["gh", "issue", "create", "--title", f"Held: {ctx.slug}", "--body", body, "--label", "held"]
    if owner and "/" not in owner and "-" not in owner[:1]:
        cmd += ["--assignee", owner]
    r = subprocess.run(cmd, check=False, capture_output=True, text=True)
    if r.returncode != 0 and "--assignee" in cmd:  # the owner may not be a valid GitHub login: open it unassigned
        r = subprocess.run(cmd[:cmd.index("--assignee")], check=False, capture_output=True, text=True)
    if r.returncode == 0:
        ctx.log.emit("hold", "decision", f"Opened a GitHub issue for this hold: {r.stdout.strip()}", {"issue": r.stdout.strip()})
    else:
        ctx.log.emit("hold", "fallback", f"Could not open a GitHub issue for this hold: {(r.stderr or '').strip()[:200]}")
