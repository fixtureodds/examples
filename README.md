# FixtureOdds examples

Football stat-market odds for your code and your AI agents: fouls, offsides, shots, shots on target, corners and cards lines (match totals, team totals, handicaps and halves), with every price change stored.

This repository shows how to call the [FixtureOdds](https://fixtureodds.com) JSON API and how to connect its MCP server to ChatGPT, Claude, Cursor, VS Code and other clients.

[Docs](https://fixtureodds.com/docs) · [API reference](https://fixtureodds.com/docs/api) · [OpenAPI](https://fixtureodds.com/openapi.yaml) · [Python library](https://github.com/fixtureodds/fixtureodds-python) · [Node.js library](https://github.com/fixtureodds/fixtureodds-node) · [MCP server](https://fixtureodds.com/docs/mcp) · [Stat markets](https://fixtureodds.com/markets) · [Pricing](https://fixtureodds.com/pricing)

## Try it without an account

The key `demo` works without signing up:

```bash
curl "https://fixtureodds.com/api/v1/1xbet/fixtures?family=corners" \
  -H "Authorization: Bearer demo"
```

It covers the next five upcoming fixtures that have stat markets (featured leagues first), with 7 days of price history, 10 requests a minute and 100 a day per IP address. Any other fixture returns `403 demo_limited`. The examples below use `demo` when `FIXTUREODDS_KEY` is not set, so you can clone and run them straight away.

## Get a key

1. [Create an account](https://fixtureodds.com/app/signup) and start the free 7-day trial. No card or wallet needed.
2. Create an API key in the dashboard. It is shown once.
3. Keep it in your environment:

```bash
export FIXTUREODDS_KEY=fo_live_...
```

## The API in one request

Each bookmaker is its own API under `/api/v1/{site}`, where `{site}` is its code. Today that is `1xbet`; [the sites page](https://fixtureodds.com/docs/sites) lists what is live.

```bash
curl "https://fixtureodds.com/api/v1/1xbet/fixtures?family=corners&limit=5" \
  -H "Authorization: Bearer $FIXTUREODDS_KEY"
```

Every response is `{ "data": ..., "meta": ... }`. Prices are decimal by default (`format=american` or `format=fractional` also work), and each response carries your remaining daily quota in `X-RateLimit-*` headers.

## Examples

| File | What it does |
|---|---|
| [`python/quickstart.py`](python/quickstart.py) | Lists upcoming fixtures with fouls markets and prints one fixture's fouls lines |
| [`python/line_movement.py`](python/line_movement.py) | Finds a fixture's main total line (corners by default) and prints how its Over price moved, change by change; `--plot` draws it |
| [`node/quickstart.mjs`](node/quickstart.mjs) | Pages through upcoming fixtures with corners markets and counts them by league |

```bash
python3 python/quickstart.py
python3 python/line_movement.py --family yellow_cards
node node/quickstart.mjs
```

The Python examples use only the standard library (`--plot` needs `pip install matplotlib`); the Node example needs Node.js 20 or later.

## Official libraries

For real projects, the official clients cover every endpoint, follow the cursor across pages, retry server errors and per-minute limits, and raise typed errors. Both are MIT-licensed:

| Language | Install | Package and source |
|---|---|---|
| Python 3.10+ | `pip install fixtureodds` | [PyPI](https://pypi.org/project/fixtureodds/) · [fixtureodds/fixtureodds-python](https://github.com/fixtureodds/fixtureodds-python) |
| TypeScript and JavaScript (Node.js 20+, Deno, Bun) | `npm install fixtureodds` | [npm](https://www.npmjs.com/package/fixtureodds) · [fixtureodds/fixtureodds-node](https://github.com/fixtureodds/fixtureodds-node) |

```python
from fixtureodds import FixtureOdds

client = FixtureOdds(api_key="demo")
for fixture in client.list_fixtures(family="corners", limit=5):
    print(fixture["startsAt"], fixture["home"], "v", fixture["away"])
```

```ts
import { FixtureOdds } from "fixtureodds";

const client = new FixtureOdds({ apiKey: "demo" });
for (const fixture of await client.listFixtures({ family: "corners", limit: 5 })) {
  console.log(fixture.startsAt, fixture.home, "v", fixture.away);
}
```

Without an explicit key, both read `FIXTUREODDS_API_KEY`, or the `FIXTUREODDS_KEY` used here.

## Connect an AI agent (MCP)

Server URL: `https://fixtureodds.com/mcp` (Streamable HTTP). Clients that support OAuth open a FixtureOdds page where you approve them; no key to copy. Others send an API key as `Authorization: Bearer` (or `x-api-key`); `demo` works here too, on the same five fixtures.

| Client | How |
|---|---|
| ChatGPT | On the web: chatgpt.com/plugins → **+** → **Add custom MCP server** → the URL above, authentication **OAuth** → approve FixtureOdds. Then pick it with `@` in a chat. |
| Claude (web, desktop, mobile) | Open [FixtureOdds in Claude's connector directory](https://claude.ai/directory/fixtureodds), connect it, then sign in and approve. |
| Claude Code | [`mcp/claude-code.sh`](mcp/claude-code.sh), or commit [`mcp/project.mcp.json`](mcp/project.mcp.json) as `.mcp.json` |
| Cursor | [`mcp/cursor.mcp.json`](mcp/cursor.mcp.json) in `~/.cursor/mcp.json`, then **Authenticate** |
| VS Code (Copilot) | [`mcp/vscode.mcp.json`](mcp/vscode.mcp.json) as `.vscode/mcp.json` |
| Codex | [`mcp/codex.config.toml`](mcp/codex.config.toml) |

Six read-only tools: `list_sites`, `list_fixtures`, `find_fixture`, `get_markets`, `get_stats`, `get_price_history`. Try asking:

- *What are the corners lines for Saturday's Premier League matches?*
- *How has the fouls total for Arsenal v Chelsea moved since Monday?*
- *List tomorrow's fixtures that have a shots on target market.*

Each tool call counts as one request against your plan's quota, the same as the API.

## Good to know

- Market and selection names stay as the bookmaker writes them; the `family` tag (`fouls`, `offsides`, `shots`, `shots_on_target`, `corners`, `yellow_cards`) lets you filter without parsing names.
- Prematch prices refresh about every 5 minutes, faster for featured leagues and matches close to kick-off. Live in-play odds are not available yet.
- How far back price history goes depends on your plan.

FixtureOdds is independent and not affiliated with, endorsed or sponsored by any bookmaker; bookmaker names only say where the prices come from. The data is information for analysis and software, not betting advice. For adults (18+).

## License

The code in this repository is MIT licensed. Use of the FixtureOdds API is governed by its [terms](https://fixtureodds.com/legal/terms).
