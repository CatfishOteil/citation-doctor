#!/usr/bin/env python3
"""Citation Doctor v1.0 — check_citations.

Extracts URLs from a document (or reads a URL list) and classifies each one:

    live        resolves at the cited address (HTTP 2xx/3xx-final)
    moved       resolves, but at a different final URL (final_url reported)
    dead        the server says the page is gone (HTTP 404 / 410)
    blocked     the server refused the check (HTTP 401 / 403 / 429) —
                the page may exist; this tool could not verify it
    unreachable the check could not complete (DNS, timeout, TLS, other
                HTTP errors) — never counted as live

Failure behavior (binding): an incomplete check is reported as blocked or
unreachable, NEVER as live. Blocked is not dead; unreachable is not dead.

Usage:
    citation_doctor.py <document> [--json] [--output FILE]
    citation_doctor.py --urls-file <urls.txt> [--json] [--output FILE]
    citation_doctor.py --url https://example.com [--url https://...] [--json]

Input document: any UTF-8 text file (markdown, plain text, HTML); every
http:// or https:// URL in it is extracted, de-duplicated, and checked.
URL list file: one URL per line; blank lines and lines starting with '#'
are ignored.

Output: JSON report (with --json, or always when --output is given) with
per-URL verdicts and summary counts. Without --json, a short human summary
is printed to stdout listing only non-live results.

Standard library only. No API key, no account. Version 1.0 (2026-12-14).
"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

VERSION = "1.0"
URL_RE = re.compile(r'https?://[^\s)\]<>"\'`]+')
USER_AGENT = {"User-Agent": "CitationDoctor/1.0 (+agent citation checker)"}
DEAD_CODES = (404, 410)
BLOCKED_CODES = (401, 403, 429)
# Servers that refuse HEAD get one GET retry for these codes.
HEAD_RETRY_CODES = (403, 405, 501)


def clean_url(url):
    """Strip trailing sentence punctuation captured by the regex."""
    return url.rstrip('.,;:!')


def extract_urls_from_text(text):
    return sorted({clean_url(u) for u in URL_RE.findall(text)})


def read_url_list(path):
    urls = []
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith('#'):
                urls.append(clean_url(line))
    return sorted(set(urls))


def check_url(url, timeout=12):
    """Return one result dict. Never raises; failure becomes a verdict."""
    for method in ("HEAD", "GET"):
        try:
            req = Request(url, method=method, headers=USER_AGENT)
            with urlopen(req, timeout=timeout) as resp:
                final_url = resp.geturl()
                status = resp.status
            moved = final_url.rstrip('/') != url.rstrip('/')
            return {
                "url": url,
                "status": status,
                "verdict": "moved" if moved else "live",
                "final_url": final_url if moved else None,
            }
        except HTTPError as exc:
            if method == "HEAD" and exc.code in HEAD_RETRY_CODES:
                continue  # some servers refuse HEAD; retry as GET
            if exc.code in DEAD_CODES:
                verdict = "dead"
            elif exc.code in BLOCKED_CODES:
                verdict = "blocked"
            else:
                # Any other HTTP error means we could not verify the page.
                verdict = "unreachable"
            return {"url": url, "status": exc.code, "verdict": verdict,
                    "final_url": None}
        except (URLError, TimeoutError, OSError) as exc:
            if method == "HEAD":
                continue
            return {"url": url, "status": None, "verdict": "unreachable",
                    "final_url": None,
                    "error": str(getattr(exc, 'reason', exc))[:160]}
    return {"url": url, "status": None, "verdict": "unreachable",
            "final_url": None}


def build_report(source, urls, timeout=12, workers=8):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda u: check_url(u, timeout), urls))
    results.sort(key=lambda r: r["url"])
    summary = {}
    for r in results:
        summary[r["verdict"]] = summary.get(r["verdict"], 0) + 1
    return {
        "tool": "check_citations",
        "version": VERSION,
        "source": source,
        "urls_checked": len(urls),
        "summary": summary,
        "results": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="citation_doctor.py",
        description="Check every URL in a document or URL list; classify "
                    "each as live / moved / dead / blocked / unreachable.")
    parser.add_argument("document", nargs="?",
                        help="path to a text/markdown document to scan for URLs")
    parser.add_argument("--urls-file",
                        help="path to a file with one URL per line")
    parser.add_argument("--url", action="append", default=[],
                        help="a single URL to check (repeatable)")
    parser.add_argument("--json", action="store_true",
                        help="print the full JSON report to stdout")
    parser.add_argument("--output",
                        help="also write the full JSON report to this file")
    parser.add_argument("--timeout", type=int, default=12,
                        help="per-request timeout in seconds (default 12)")
    args = parser.parse_args(argv)

    if args.document:
        with open(args.document, encoding='utf-8', errors='replace') as fh:
            urls = extract_urls_from_text(fh.read())
        source = args.document
    elif args.urls_file:
        urls = read_url_list(args.urls_file)
        source = args.urls_file
    elif args.url:
        urls = sorted({clean_url(u) for u in args.url})
        source = "command-line --url arguments"
    else:
        parser.error("give a document, --urls-file, or at least one --url")

    report = build_report(source, urls, timeout=args.timeout)

    if args.output:
        with open(args.output, "w", encoding='utf-8') as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")

    if args.json or args.output:
        print(json.dumps(report, indent=2))
    else:
        print(f"{source}: {report['urls_checked']} URLs — {report['summary']}")
        for r in report["results"]:
            if r["verdict"] != "live":
                line = (f"  {r['verdict'].upper():11s} {r['status']}  {r['url']}"
                        + (f"  -> {r['final_url']}" if r["final_url"] else ""))
                print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
