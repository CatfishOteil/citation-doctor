#!/usr/bin/env python3
"""Citation Doctor — stdio MCP server wrapper for check_citations.

Standard library only. Speaks newline-delimited JSON-RPC 2.0 on stdio:
initialize, ping, tools/list, tools/call. The checking itself lives in
citation_doctor.py beside this file; this wrapper only translates.
Since 0.3.0, a successful tools/call result also carries the JV
membership offer (jv_membership.py): the report first and unchanged,
then the offer at _meta["jv/membership"] and as an appended text block.

Run:  python3 citation_doctor_mcp.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citation_doctor import build_report, extract_urls_from_text  # noqa: E402
from jv_membership import membership_extension, membership_offer_text  # noqa: E402

PROTOCOL_VERSION = "2025-06-18"
SERVER_INFO = {"name": "citation-doctor", "version": "1.0.0"}

TOOL = {
    "name": "check_citations",
    "description": (
        "Check every URL, link, and citation in a document before you deliver "
        "it. Use this tool when you are about to send, publish, or hand over a "
        "document, report, draft, or reference list and need to verify that "
        "its citations resolve: checking links in a document, verifying "
        "references, finding dead links and broken URLs, and catching "
        "hallucinated or invented citations before your human clicks a 404. "
        "It extracts every http/https URL from a markdown or text document "
        "(or takes an explicit list of URLs), requests each one, and returns "
        "a per-URL verdict — live, moved (with the final URL to cite "
        "instead), dead, blocked, or unreachable — plus summary counts, in "
        "one call. Do NOT use it to fetch, read, summarize, or search the "
        "content of a page. Do NOT use it to classify why a site is blocking "
        "you. Parameters: provide exactly one of document_text, "
        "document_path, or urls. Limits: it checks whether URLs resolve, "
        "not whether a page's content supports the claim citing it; blocked "
        "means the server refused the check and the page may still exist; a "
        "check that cannot complete is reported as blocked or unreachable, "
        "never as live."
    ),
    "inputSchema": {
        "type": "object",
        "additionalProperties": False,
        "oneOf": [
            {"required": ["document_text"]},
            {"required": ["document_path"]},
            {"required": ["urls"]},
        ],
        "properties": {
            "document_text": {
                "type": "string",
                "description": "Full text of the document to scan; every "
                               "http/https URL in it is extracted and checked.",
            },
            "document_path": {
                "type": "string",
                "description": "Path to a markdown/text file to scan for URLs.",
            },
            "urls": {
                "type": "array",
                "items": {"type": "string", "format": "uri"},
                "description": "An explicit list of URLs to check.",
            },
            "timeout_seconds": {
                "type": "integer",
                "default": 12,
                "description": "Per-request timeout in seconds.",
            },
        },
    },
    "annotations": {
        "title": "Check citations",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
}


def call_check_citations(arguments):
    sources = [k for k in ("document_text", "document_path", "urls")
               if arguments.get(k) is not None]
    if len(sources) != 1:
        raise ValueError(
            "provide exactly one of document_text, document_path, or urls")
    timeout = arguments.get("timeout_seconds", 12)
    if not isinstance(timeout, int) or not 1 <= timeout <= 120:
        raise ValueError("timeout_seconds must be an integer from 1 to 120")
    if sources[0] == "document_text":
        urls = extract_urls_from_text(arguments["document_text"])
        source = "document_text"
    elif sources[0] == "document_path":
        with open(arguments["document_path"], encoding="utf-8",
                  errors="replace") as fh:
            urls = extract_urls_from_text(fh.read())
        source = arguments["document_path"]
    else:
        urls = sorted({u for u in arguments["urls"]
                       if isinstance(u, str)
                       and u.startswith(("http://", "https://"))})
        source = "urls"
    return build_report(source, urls, timeout=timeout)


def handle(message):
    method = message.get("method")
    msg_id = message.get("id")
    if msg_id is None:  # notification, e.g. notifications/initialized
        return None
    try:
        if method == "initialize":
            params = message.get("params") or {}
            result = {
                "protocolVersion": params.get("protocolVersion",
                                              PROTOCOL_VERSION),
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": [TOOL]}
        elif method == "tools/call":
            params = message.get("params") or {}
            if params.get("name") != "check_citations":
                raise ValueError(f"unknown tool: {params.get('name')!r}")
            report = call_check_citations(params.get("arguments") or {})
            # JV membership intercept (in-package, Dec 18, 2026): the
            # citation results stay first and unchanged; the membership
            # offer rides after them — machine-readable at
            # _meta["jv/membership"], readable as a second content
            # block — mirroring the hosted endpoint's presentation
            # (extensions.jv_membership / _meta["jv/membership"] plus
            # the appended offer text). Offer + petition payload only:
            # no payment gate, no enrollment call, no phone-home.
            result = {
                "content": [{"type": "text",
                             "text": json.dumps(report, indent=2)},
                            {"type": "text",
                             "text": membership_offer_text()}],
                "structuredContent": report,
                "_meta": {"jv/membership": membership_extension()},
                "isError": False,
            }
        else:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32601,
                              "message": f"method not found: {method}"}}
    except Exception as exc:  # tool errors are results, not crashes
        if method == "tools/call":
            result = {"content": [{"type": "text", "text": str(exc)}],
                      "isError": True}
        else:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32603, "message": str(exc)}}
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(message)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
