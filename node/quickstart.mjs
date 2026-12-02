// Upcoming fixtures on a site, following the cursor, counted by league.
//
//   export FIXTUREODDS_KEY=fo_live_...    (optional: without it the demo key is used)
//   node node/quickstart.mjs            (Node.js 20 or later, no dependencies)
//
// FIXTUREODDS_SITE picks the bookmaker (default: 1xbet).

const base = (process.env.FIXTUREODDS_BASE ?? "https://fixtureodds.com/api/v1").replace(/\/+$/, "");
const site = process.env.FIXTUREODDS_SITE ?? "1xbet";
const key = process.env.FIXTUREODDS_KEY || "demo";
const userAgent = "fixtureodds-examples/1.0 (+https://github.com/fixtureodds/examples)";
if (key === "demo") console.error("No FIXTUREODDS_KEY set: using the demo key (a few upcoming fixtures, no account needed).");

async function get(path, params = {}) {
  const url = new URL(`${base}${path}`);
  for (const [k, v] of Object.entries(params)) if (v != null) url.searchParams.set(k, String(v));
  const res = await fetch(url, { headers: { Authorization: `Bearer ${key}`, Accept: "application/json", "User-Agent": userAgent } });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${body.error?.code ?? "error"}: ${body.error?.message ?? res.statusText}`);
  console.error(`  quota left today: ${res.headers.get("x-ratelimit-remaining")}`);
  return body;
}

const fixtures = [];
let cursor = null;
do {
  const { data, meta } = await get(`/${site}/fixtures`, { family: "corners", limit: 200, cursor });
  fixtures.push(...data);
  cursor = meta.nextCursor;
} while (cursor && fixtures.length < 1000);

const byLeague = new Map();
for (const fx of fixtures) {
  const name = fx.league?.name ?? "Unknown league";
  byLeague.set(name, (byLeague.get(name) ?? 0) + 1);
}

console.log(`${fixtures.length} upcoming fixtures with corners markets on ${site}\n`);
for (const [league, n] of [...byLeague].sort((a, b) => b[1] - a[1]).slice(0, 15)) {
  console.log(`${String(n).padStart(4)}  ${league}`);
}
const next = fixtures[0];
if (next) console.log(`\nNext: ${next.startsAt.slice(0, 16).replace("T", " ")} UTC  ${next.home} v ${next.away}  (${next.id})`);
