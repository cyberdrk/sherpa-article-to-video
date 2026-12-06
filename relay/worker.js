// The relay: lets the static run page start a run, approve a gate, and watch events live.
// Holds no model keys. Secrets: GH_TOKEN (fine-grained, this repo, Actions write), SHARED_SECRET, PASSCODE.
const URLRE = /^https:\/\/sherpa\.pocketfm\.com\/academy\/[a-z0-9-]+\/[a-z0-9-]+\/?$/;
const CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "content-type,x-signature",
              "access-control-allow-methods": "GET,POST,OPTIONS"};
const json = (o, s = 200) => new Response(JSON.stringify(o), {status: s, headers: {...CORS, "content-type": "application/json"}});

async function dispatch(env, inputs) {
  const r = await fetch(`https://api.github.com/repos/${env.REPO}/actions/workflows/run.yml/dispatches`, {
    method: "POST", body: JSON.stringify({ref: "main", inputs}),
    headers: {authorization: `Bearer ${env.GH_TOKEN}`, accept: "application/vnd.github+json",
              "user-agent": "a2v-relay", "content-type": "application/json"}});
  return r.status === 204;
}

async function allowRun(env) {          // at most 6 runs an hour, from the page
  const now = Date.now();
  const arr = JSON.parse((await env.KV.get("rate")) || "[]").filter(t => now - t < 3600e3);
  if (arr.length >= 6) return false;
  arr.push(now); await env.KV.put("rate", JSON.stringify(arr));
  return true;
}

async function hmacHex(secret, body) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), {name: "HMAC", hash: "SHA-256"}, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(body));
  return [...new Uint8Array(sig)].map(x => x.toString(16).padStart(2, "0")).join("");
}

// Compare passcodes ignoring stray spaces or line breaks from copy and paste; never accept an empty one.
const passOk = (given, real) => { const g = String(given || "").trim(), r = String(real || "").trim(); return r.length > 0 && g === r; };

export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return new Response(null, {headers: CORS});
    const u = new URL(req.url);
    if (u.pathname === "/start" && req.method === "POST") {
      const b = await req.json().catch(() => ({}));
      if (!passOk(b.passcode, env.PASSCODE)) return json({error: "wrong passcode"}, 403);
      if (!URLRE.test(b.url || "")) return json({error: "not a Sherpa academy article URL"}, 400);
      if (!(await allowRun(env))) return json({error: "too many runs this hour; replay a sample instead"}, 429);
      const slug = b.url.replace(/\/$/, "").split("/").pop().replace(/-/g, "_").slice(0, 24);
      const id = "live_" + new Date().toISOString().replace(/[-:T.Z]/g, "").slice(0, 12) + "_" + slug;
      const ok = await dispatch(env, {url: b.url, stack: "premium", run_id: id, approvals: "required"});
      return ok ? json({run_id: id}) : json({error: "GitHub would not start the run"}, 502);
    }
    if (u.pathname === "/approve" && req.method === "POST") {
      const b = await req.json().catch(() => ({}));
      if (!passOk(b.passcode, env.PASSCODE)) return json({error: "wrong passcode"}, 403);
      if (!/^[a-z0-9_]+$/.test(b.run_id || "") || !URLRE.test(b.url || "")) return json({error: "bad request"}, 400);
      const approve = JSON.stringify([{gate: String(b.gate || ""), approved: !!b.approved,
                                      note: String(b.note || "").slice(0, 1000), by: String(b.by || "reviewer (run page)"),
                                      back_to: /^[0-9a-z_]{2,20}$/.test(b.back_to || "") ? b.back_to : ""}]);
      const ok = await dispatch(env, {url: b.url, stack: "premium", run_id: b.run_id, approvals: "required", approve});
      return ok ? json({ok: true}) : json({error: "GitHub would not resume the run"}, 502);
    }
    if (u.pathname === "/resume" && req.method === "POST") {   // start a held run again under the same name
      const b = await req.json().catch(() => ({}));
      if (!passOk(b.passcode, env.PASSCODE)) return json({error: "wrong passcode"}, 403);
      if (!/^[a-z0-9_]+$/.test(b.run_id || "")) return json({error: "bad request"}, 400);
      // The article link and stack come from the run's own record, so only a held run of a Sherpa article can restart.
      const st = await fetch(`https://raw.githubusercontent.com/${env.REPO}/main/runs/${b.run_id}/status.json`, {cf: {cacheTtl: 0}})
        .then(r => r.ok ? r.json() : null).catch(() => null);
      if (!st || st.status !== "held") return json({error: "this run is not held. If it held in the last few minutes, try again shortly"}, 409);
      if (!URLRE.test(st.url || "")) return json({error: "the run's article link is not a Sherpa academy article"}, 400);
      if (!(await allowRun(env))) return json({error: "too many runs this hour"}, 429);
      const ok = await dispatch(env, {url: st.url, stack: st.stack === "lean" ? "lean" : "premium", run_id: b.run_id, approvals: "required"});
      return ok ? json({ok: true}) : json({error: "GitHub would not resume the run"}, 502);
    }
    const m = u.pathname.match(/^\/events\/([a-z0-9_]+)$/);
    if (m && req.method === "POST") {           // a batch of event lines from the GitHub job, signed
      const body = await req.text();
      if ((await hmacHex(env.SHARED_SECRET, body)) !== req.headers.get("x-signature")) return json({error: "bad signature"}, 401);
      const k = "ev:" + m[1];
      const list = JSON.parse((await env.KV.get(k)) || "[]");
      for (const line of body.split("\n")) if (line.trim()) list.push(line);
      await env.KV.put(k, JSON.stringify(list.slice(-4000)), {expirationTtl: 7 * 86400});
      return json({ok: true, n: list.length});
    }
    if (m && req.method === "GET") {
      const list = JSON.parse((await env.KV.get("ev:" + m[1])) || "[]");
      // "from" is a position in the list. Step numbers restart when a run resumes after an approval, so they cannot be used to page.
      if (u.searchParams.has("from")) return json({events: list.slice(Math.max(0, +u.searchParams.get("from") || 0)), total: list.length});
      const after = +(u.searchParams.get("after") || 0);
      return json({events: list.filter(l => { try { return JSON.parse(l).seq > after; } catch (e) { return false; } })});
    }
    return json({service: "article-to-video relay", ok: true});
  }
};
