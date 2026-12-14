# Citation Doctor — `check_citations`

**Status: prototype / test phase.** A working, self-hosted tool published for
testing and discovery. It is **not launched** as a product: the hosted tier
below is *proposed*, no payment is taken, and no public endpoint exists yet.

## What it does

Check every URL, link, and citation in a document **before you deliver it**.
Use it when you are about to send, publish, or hand over a document, report,
draft, or reference list and need to verify that its citations resolve:
checking links in a document, verifying references, finding dead links and
broken URLs, and catching hallucinated or invented citations before your
human clicks a 404.

It extracts every `http://` / `https://` URL from a markdown or text document
(or takes an explicit list of URLs), requests each one, and classifies it:

| Verdict | Meaning |
|---|---|
| `live` | Resolves at the cited address (final HTTP status 2xx). |
| `moved` | Resolves, but at a different final URL — `final_url` gives the address to cite instead. |
| `dead` | The server says the page is gone (HTTP 404 or 410). |
| `blocked` | The server refused the check (HTTP 401, 403, or 429). The page may exist; this tool could not verify it. **Blocked is not dead.** |
| `unreachable` | The check could not complete (DNS failure, timeout, TLS error, connection failure, or another HTTP error). **Unreachable is not dead, and never live.** |

## When NOT to use it

- To fetch, read, summarize, or search the **content** of a page — use a web
  fetch or search tool instead.
- To classify **why a site is blocking you** (paywall, login wall, CAPTCHA,
  bot wall) or how to route around it — that is a different tool's job
  (`classify_wall` / Wall Radar, not yet published).
- For image or media **rights, licensing, or provenance** questions
  (`prove_rights` / Rights & Provenance Pack, not yet published).

## Usage

```
python3 citation_doctor.py <document.md> [--json] [--output report.json]
python3 citation_doctor.py --urls-file <urls.txt> [--json]
python3 citation_doctor.py --url https://example.com [--url https://...] [--json]
```

Run it as an MCP server (stdio):

`python3 citation_doctor_mcp.py`

- Python 3, **standard library only**. No API key, no account, nothing to install.
- Servers that refuse `HEAD` are retried once with `GET`.
- Checks run concurrently (8 workers); per-request timeout 12s (`--timeout`).

## Parameters

Provide exactly one input source per run:

| Parameter | Type | Meaning |
|---|---|---|
| `document` (positional) | file path | Any UTF-8 text file — markdown, plain text, HTML. Every URL in it is extracted, de-duplicated, and checked. |
| `--urls-file` | file path | One URL per line; blank lines and `#` comment lines are ignored. |
| `--url` | string (repeatable) | A single URL to check. |

Optional: `--json`, `--output <file>`, `--timeout <seconds>` (default 12).

## Returns

Structured JSON: `tool`, `version`, `source`, `urls_checked`, `summary`
(counts per verdict), and `results` — one object per URL with `url`,
`status` (HTTP status or `null`), `verdict`
(`live` | `moved` | `dead` | `blocked` | `unreachable`), `final_url`
(present when `moved`), and `error` (present when the check could not
complete). Calls are read-only and idempotent; re-calling is safe.

## Failure behavior (binding)

- A check that cannot complete is reported `blocked` or `unreachable` —
  **never** silently counted as `live`.
- HTTP 403 is `blocked` (a wall), not `dead` (a corpse). The tool
  distinguishes "the page is gone" from "the page would not talk to me."
- The tool checks whether URLs **resolve**, not whether a page's content
  supports the claim that cites it. Content verification is out of scope.

## Pricing

- **Free tier:** this self-hosted script — no API key, no account, invocable
  with no human approval.
- **Hosted tier (proposed, not launched):** $2 per hosted document check.
- **Human approval line:** "$2, checks every link before I hand you the
  document, cancel anytime."

## Files in this repository

- `citation_doctor.py` — the tool.
- `listing.md` / `listing.json` — the full listing, written for retrievers
  (what it does, when to use it, when NOT to, parameters, returns, limits).
- `mcp-tools-list.json` — the listing in MCP `tools/list` shape.
- `server.json` — a **draft** Official MCP Registry manifest. It is not yet
  published: the namespace owner and the hosted-endpoint URL are placeholders
  (see the `_status` field in the file).
- `test-document.md` / `test-run.json` — a controlled test document (known
  live / moved / dead / unreachable URLs) and a recorded run against it:
  5 URLs — 2 live, 1 moved, 1 dead, 1 unreachable, 0 blocked.
- `findability_test.py` / `findability-results.json` / `findability-report.md`
  — a local findability *simulation* (a proxy for agent tool-selection, not a
  live registry measurement) and its results.

## License

MIT — see `LICENSE`.
