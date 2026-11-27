// Piggy Dipper (piggydipper.com) downtime alarm. Runs every minute on Cloudflare (free), no PC needed.
// - Checks each site for HTTP 200 and the word "WriteRiff".
// - 2 failed checks in a row (about 1-2 minutes) = DOWN: Pushover emergency alarm (siren, repeats every 2 min until acknowledged).
// - Back up: cancels the repeating alarm and sends one normal "back up" message.
// - State lives in KV and is written only when something changes.
// Secrets PUSHOVER_USER and PUSHOVER_TOKEN are entered by the owner in Cloudflare. Nothing is logged that is private.
const SITES = ["https://piggydipper.com/", "https://www.piggydipper.com/"];
const MUST_CONTAIN = "Piggy Dipper";
const NAME = "piggydipper.com";
const FAILS_NEEDED = 2;

async function checkOnce(url) {
  try {
    const r = await fetch(url, { headers: { "Cache-Control": "no-cache", "User-Agent": "piggydipper-uptime-check (Cloudflare Worker)" }, signal: AbortSignal.timeout(20000), redirect: "follow", cf: { cacheTtl: 0 } });
    if (r.status !== 200) return `status ${r.status}`;
    const body = (await r.text()).slice(0, 400000);
    // Cloudflare sometimes hands this checker a tiny JavaScript stub page instead of the site. That is the checker being blocked, not the site being down.
    if (!body.includes(MUST_CONTAIN) && body.length < 1000 && /window\.location/.test(body)) return "BLOCKED";
    if (!body.includes(MUST_CONTAIN)) return `page content missing (got ${body.length} chars, server ${r.headers.get("server")}, starts: ${body.replace(/\s+/g, " ").slice(0, 80)})`;
    return null;
  } catch (e) {
    return (e && e.name) || "error";
  }
}

async function pushover(env, title, message, priority = 0) {
  const p = { token: env.PUSHOVER_TOKEN, user: env.PUSHOVER_USER, title, message, priority: String(priority), url: SITES[0], url_title: "Open the site" };
  if (priority === 2) Object.assign(p, { retry: "120", expire: "10800", sound: "siren" });
  const r = await fetch("https://api.pushover.net/1/messages.json", { method: "POST", body: new URLSearchParams(p) });
  const j = await r.json().catch(() => ({}));
  return j.receipt || null;
}

async function cancel(env, receipt) {
  if (!receipt) return;
  try { await fetch(`https://api.pushover.net/1/receipts/${receipt}/cancel.json`, { method: "POST", body: new URLSearchParams({ token: env.PUSHOVER_TOKEN }) }); } catch {}
}

async function run(env, { test = false } = {}) {
  if (!env.PUSHOVER_USER || !env.PUSHOVER_TOKEN) { console.log("Pushover secrets not added yet; skipping."); return "no secrets"; }
  if (test) {
    const r = await pushover(env, `TEST: ${NAME} is down`, "This is a test of the downtime alarm. Acknowledge it in Pushover to stop it repeating.", 2);
    await new Promise((res) => setTimeout(res, 30000));
    await cancel(env, r);
    await pushover(env, `TEST: ${NAME} is back up`, "Test finished. Real alarms work the same way.", 0);
    return "test sent";
  }
  const problems = {};
  for (const u of SITES) {
    let p = null;
    for (let i = 0; i < 3; i++) { p = await checkOnce(u); if (!p) break; if (i < 2) await new Promise((res) => setTimeout(res, 8000)); }
    if (p === "BLOCKED") { console.log("checker blocked, not counted as down:", u); p = null; }
    if (p) problems[u] = p;
  }
  const raw = await env.STATE.get("state");
  const state = raw ? JSON.parse(raw) : { down: false, fails: 0 };
  const now = new Date().toISOString();
  if (Object.keys(problems).length) {
    console.log("PROBLEM:", Object.keys(problems).join(", "));
    if (state.down) return "still down";
    state.fails += 1;
    if (state.fails >= FAILS_NEEDED) {
      const detail = Object.entries(problems).map(([u, p]) => `${u} (${p})`).join("; ");
      const receipt = await pushover(env, `${NAME} is DOWN`, `Not loading: ${detail}. Failed ${state.fails} checks in a row.`, 2);
      Object.assign(state, { down: true, since: now, receipt });
    }
    await env.STATE.put("state", JSON.stringify(state));
    return "problem";
  }
  if (state.down) {
    const minutes = Math.round((Date.now() - Date.parse(state.since)) / 60000);
    await cancel(env, state.receipt);
    await pushover(env, `${NAME} is back up`, `The site is loading again. It was down for about ${minutes} minutes.`, 0);
    await env.STATE.put("state", JSON.stringify({ down: false, fails: 0 }));
  } else if (state.fails) {
    await env.STATE.put("state", JSON.stringify({ down: false, fails: 0 }));
  }
  return "ok";
}

export default {
  async scheduled(event, env, ctx) { ctx.waitUntil(run(env)); },
  // Manual check: open /status-check?key=<TEST_KEY> ; add &test=1 to send the test alarm.
  async fetch(request, env) {
    const u = new URL(request.url);
    if (!env.TEST_KEY || u.searchParams.get("key") !== env.TEST_KEY) return new Response("Not found", { status: 404 });
    return new Response(await run(env, { test: u.searchParams.get("test") === "1" }));
  },
};
