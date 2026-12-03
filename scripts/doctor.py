"""Setup check, run on GitHub's machines. Reports present/missing and working/failing only.
Never prints a secret's value. Writes status/doctor.json and a summary table."""
import json, os, subprocess, sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import yaml
MODELS = yaml.safe_load(open("config/models.yaml"))
REPO = os.environ.get("GITHUB_REPOSITORY", "cyberdrk/sherpa-article-to-video")
out = []


def check(name, fn):
    try:
        ok, note = fn()
    except Exception as e:  # never include request headers or keys in the note
        ok, note = False, f"{type(e).__name__}: {str(e)[:160]}"
    out.append({"check": name, "ok": ok, "note": note})


def present(k):
    return bool(os.environ.get(k))


for k in ["ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GOOGLE_API_KEY", "ELEVENLABS_API_KEY", "VIDIQ_API_KEY",
          "DEMO_PASSCODE", "RELAY_SHARED_SECRET", "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "RELAY_GITHUB_TOKEN"]:
    out.append({"check": f"secret {k}", "ok": present(k), "note": "present" if present(k) else "missing"})


def anthropic():
    if not present("ANTHROPIC_API_KEY"): return False, "no key"
    m = os.environ.get("ANTHROPIC_MODEL", MODELS["anthropic"])
    r = requests.post("https://api.anthropic.com/v1/messages", timeout=60, headers={
        "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"},
        json={"model": m, "max_tokens": 5, "messages": [{"role": "user", "content": "Say ok"}]})
    return r.ok, f"{m}: HTTP {r.status_code}" + ("" if r.ok else f" {r.text[:160]}")


def openai_text():
    if not present("OPENAI_API_KEY"): return False, "no key"
    m = os.environ.get("OPENAI_MODEL", MODELS["openai"])
    r = requests.post("https://api.openai.com/v1/chat/completions", timeout=60,
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": m, "messages": [{"role": "user", "content": "Say ok"}], "max_completion_tokens": 20})
    return r.ok, f"{m}: HTTP {r.status_code}" + ("" if r.ok else f" {r.text[:200]}")


def openai_models():
    if not present("OPENAI_API_KEY"): return False, "no key"
    r = requests.get("https://api.openai.com/v1/models", timeout=60, headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"})
    ids = sorted(m["id"] for m in r.json().get("data", [])) if r.ok else []
    keep = [i for i in ids if any(t in i for t in ("gpt-6", "gpt-5", "image", "sol"))][:40]
    return r.ok, ", ".join(keep) or f"HTTP {r.status_code}"


def google():
    if not present("GOOGLE_API_KEY"): return False, "no key"
    r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={os.environ['GOOGLE_API_KEY']}&pageSize=200", timeout=60)
    ids = [m["name"].split("/")[-1] for m in r.json().get("models", [])] if r.ok else []
    keep = [i for i in ids if any(t in i for t in ("gemini-4", "gemini-3", "veo", "image", "imagen", "neon"))][:40]
    return r.ok, (", ".join(keep) if r.ok else f"HTTP {r.status_code}")


def eleven():
    if not present("ELEVENLABS_API_KEY"): return False, "no key"
    h = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
    u = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers=h, timeout=60)
    tier = u.json().get("tier", "?") if u.ok else f"HTTP {u.status_code}"
    v = requests.get("https://api.elevenlabs.io/v1/voices", headers=h, timeout=60)
    n = len(v.json().get("voices", [])) if v.ok else 0
    return u.ok and v.ok, f"plan {tier}; {n} voices"


def sherpa():
    r = requests.get("https://sherpa.pocketfm.com/academy/write-your-episodes/cliffhangers", timeout=60,
                     headers={"User-Agent": "Mozilla/5.0"})
    return r.ok, f"HTTP {r.status_code}, {len(r.text)} chars (server HTML; the headless browser renders the rest)"


def youtube():
    p = subprocess.run(["yt-dlp", "--skip-download", "--print", "title", "https://www.youtube.com/watch?v=Hhk4N9A0oCA"],
                       capture_output=True, text=True, timeout=120)
    return p.returncode == 0, (p.stdout.strip()[:80] or p.stderr.strip()[-160:])


def gh(path, token):
    return requests.get(f"https://api.github.com{path}", timeout=60,
                        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})


def pages():
    r = gh(f"/repos/{REPO}/pages", os.environ.get("GITHUB_TOKEN", ""))
    return r.ok and r.json().get("build_type") == "workflow", f"HTTP {r.status_code} build_type={r.json().get('build_type') if r.ok else '?'}"


def perms():
    r = gh(f"/repos/{REPO}/actions/permissions/workflow", os.environ.get("GITHUB_TOKEN", ""))
    return r.ok and r.json().get("default_workflow_permissions") == "write", f"HTTP {r.status_code} {r.json() if r.ok else ''}"


def cloudflare():
    if not present("CLOUDFLARE_API_TOKEN"): return False, "no token"
    r = requests.get("https://api.cloudflare.com/client/v4/user/tokens/verify", timeout=60,
                     headers={"Authorization": f"Bearer {os.environ['CLOUDFLARE_API_TOKEN']}"})
    return r.ok and r.json().get("success"), f"HTTP {r.status_code}"


def cloudflare_account():
    """Does the token see the saved account, and may it use Workers KV there? Reports yes/no only, never the ID."""
    if not (present("CLOUDFLARE_API_TOKEN") and present("CLOUDFLARE_ACCOUNT_ID")): return False, "token or account ID missing"
    h = {"Authorization": f"Bearer {os.environ['CLOUDFLARE_API_TOKEN']}"}
    acc = os.environ["CLOUDFLARE_ACCOUNT_ID"].strip()
    r = requests.get("https://api.cloudflare.com/client/v4/accounts", headers=h, timeout=60)
    ids = [a.get("id") for a in (r.json().get("result") or [])] if r.ok else []
    shape = "32 hex characters" if len(acc) == 32 and all(c in "0123456789abcdef" for c in acc.lower()) else f"not 32 hex characters (length {len(acc)})"
    k = requests.get(f"https://api.cloudflare.com/client/v4/accounts/{acc}/storage/kv/namespaces", headers=h, timeout=60)
    w = requests.get(f"https://api.cloudflare.com/client/v4/accounts/{acc}/workers/scripts", headers=h, timeout=60)
    err = lambda x: "ok" if x.ok else f"HTTP {x.status_code} {((x.json().get('errors') or [{}])[0]).get('message', '')[:60]}"
    return k.ok and w.ok, (f"token sees {len(ids)} account(s); saved ID is {shape}; matches one: {'yes' if acc in ids else 'no'}; "
                           f"KV list: {err(k)}; Workers list: {err(w)}")


def relay_token():
    if not present("RELAY_GITHUB_TOKEN"): return False, "no token"
    r = gh(f"/repos/{REPO}/actions/workflows", os.environ["RELAY_GITHUB_TOKEN"])
    return r.ok, f"HTTP {r.status_code}"


def image_probe(provider):
    import importlib
    m = importlib.import_module("agent.08c_imagery.run")
    def go():
        for name, fn in m.providers():
            if name.startswith(provider + ":"):
                yield name, fn
    def run():
        notes, any_ok = [], False
        for name, fn in go():
            try:
                imgs = fn("A plain blue circle on a white background.", 1)
                notes.append(f"{name}: ok ({len(imgs)} image)"); any_ok = any_ok or bool(imgs)
            except Exception as e:
                notes.append(f"{name}: {str(e)[:150]}")
        return any_ok, "; ".join(notes) or "no key"
    return run


for name, fn in [("anthropic writer", anthropic), ("openai reviewer", openai_text), ("openai models", openai_models),
                 ("google models", google), ("elevenlabs", eleven), ("sherpa reachable", sherpa),
                 ("youtube reachable", youtube), ("github pages", pages), ("workflow permissions", perms),
                 ("cloudflare token", cloudflare), ("cloudflare account", cloudflare_account), ("relay github token", relay_token),
                 ("image openai", image_probe("openai")), ("image google", image_probe("google"))]:
    check(name, fn)

Path("status").mkdir(exist_ok=True)
Path("status/doctor.json").write_text(json.dumps(out, indent=1))
lines = ["| check | ok | note |", "|---|---|---|"] + [f"| {o['check']} | {'yes' if o['ok'] else 'NO'} | {o['note']} |" for o in out]
Path("status/doctor.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
