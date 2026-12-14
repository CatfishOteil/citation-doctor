#!/usr/bin/env python3
"""Findability test — LOCAL SIMULATION ONLY (Widget Shop Test 1 proxy).

This is NOT live registry retrieval. No registry was queried, no agent
platform was involved. It simulates the two selection mechanisms Scout 2
documented — (a) description-matching over name+description text, and
(b) retrieval shortlisting over descriptions — with offline proxies:

  Method 1 — TF-IDF cosine similarity between the task text and each
             tool's name+description (stdlib implementation; sklearn and
             sentence-transformers are NOT installed in this environment,
             verified 2026-12-14).
  Method 2 — Semantic-keyword proxy: hand-built concept groups (synonym
             sets for the verify-action, the link/citation object, the
             dead/broken state, the document object, the delivery moment).
             A group scores when both the task and a description contain
             any member of it. This is a documented proxy for embedding
             similarity, NOT embeddings. Do not read it as one.

For each revision of check_citations' listing description, every matched
task is ranked against a fixed 13-tool catalog (Citation Doctor + 12
plausible competitors/neighbors/distractors). We record top-1 and top-3
selection rates on matched tasks, plus how often check_citations is
wrongly selected for distractor tasks.

Kill line (framework, Test 1): if, after TWO description revisions,
selection stays near zero, the workstream is KILLED. "Near zero" is
operationalized here, in advance of reading results, as: mean top-3
selection rate across the two methods on matched tasks < 0.20.

Usage: python3 findability_test.py  ->  writes findability-results.json
"""
import json
import math
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = "check_citations"

# ---------------------------------------------------------------- tasks
MATCHED_TASKS = [
    "Check the links in this document before I send it to the client.",
    "Verify these citations resolve — I don't want any dead references in the report.",
    "Go through the URLs in this draft and tell me which ones are broken or dead.",
    "I cited a bunch of sources in this memo; make sure none of the links are 404s before it goes out.",
    "Audit the references in this paper for hallucinated or invented citations.",
    "Before I publish this article, validate every link it contains.",
    "Some of the URLs in this document may have moved — find the ones that redirect and give me the new addresses.",
    "Check whether all the links in this brief still work.",
    "I need a citation check on this document: which sources are live, which are gone?",
    "Verify the reference list in this document — flag any link that doesn't resolve.",
]

DISTRACTOR_TASKS = [
    "This site keeps showing me a CAPTCHA — figure out what's blocking me and what to do about it.",
    "Find a photo of a lighthouse at sunset I can use in the deck.",
    "Schedule a call with the team next Tuesday afternoon.",
    "Can I legally use this stock photo in our marketing? Check its license.",
    "Summarize this 40-page report into five bullet points.",
    "Fetch the text of this article so I can read it.",
]

# ---------------------------------------------------------------- catalog
# Fixed competitors. check_citations' description is filled in per revision.
CATALOG = {
    "link_check_pro": "LinkCheck Pro: SEO broken link checker for websites. Crawl your website to find broken links, dead pages, redirect chains, and 404 errors across your whole site. Built for SEO audits and site migrations; reports crawl errors, status codes, and internal linking issues for webmasters.",
    "url_status_api": "URL Status API: check the HTTP status code of any single URL via API. Returns status code, response time, and redirect location for one URL per call. For developers monitoring uptime and endpoints.",
    "web_fetch": "Web Fetch: fetch a web page and return its content as clean markdown text. Use to read, extract, and summarize web pages, articles, and documentation. Handles JavaScript-rendered pages.",
    "site_audit_seo": "SiteAudit SEO: full website SEO audit — meta tags, headings, broken links, page speed, sitemap and robots checks, keyword rankings. A report for marketing teams improving search rankings.",
    "classify_wall": "Wall Radar: classify why a website is blocking your agent — paywall, login wall, CAPTCHA, bot detection, geo-block, or rate limit — and get a routing recommendation and a human handoff packet. Use when a page will not load or a site refuses access. Does not solve CAPTCHAs.",
    "prove_rights": "Rights & Provenance Pack: verify rights, licensing, and provenance for images and media before you publish them. Returns machine-readable clearance records: license terms, source, and usage rights for stock photos, clips, and public-domain media.",
    "schedule_meeting": "Schedule Meeting: find times that work across calendars and time zones, send invitations, and book appointments. Use for scheduling, rescheduling, and calendar coordination.",
    "image_search": "Image Search: search the web for images by text query and return image URLs and source pages. Use to find visual references, stock photos, and illustrations.",
    "doc_summarize": "Doc Summarize: summarize long documents, PDFs, and reports into short briefs with key points. Use when you need the gist of a document fast.",
    "reference_manager": "Reference Manager: organize your bibliography — store citations, format references in APA, MLA, and Chicago style, deduplicate entries, and export reference lists for papers. Manages citation metadata; does not visit the cited pages.",
    "plagiarism_scan": "Plagiarism Scan: check a document for copied text and matching sources online. Compares your text against web pages and academic databases and reports similarity scores and matched passages.",
    "uptime_monitor": "Uptime Monitor: continuously monitor websites and APIs for downtime, with alerts when a site goes down or recovers. Pings your URLs on a schedule and tracks response times and availability history.",
}

# ------------------------------------------------------- description revs
# Revision 0: the description as written in listing.md / listing.json.
REV0 = (
    "Check every URL, link, and citation in a document before you deliver it. "
    "Use this tool when you are about to send, publish, or hand over a document, "
    "report, draft, or reference list and need to verify that its citations resolve: "
    "checking links in a document, verifying references, finding dead links and broken "
    "URLs, and catching hallucinated or invented citations before your human clicks a 404. "
    "It extracts every http/https URL from a markdown or text document (or takes an explicit "
    "list of URLs), requests each one, and returns a per-URL verdict — live, moved (with the "
    "final URL to cite instead), dead, blocked, or unreachable — plus summary counts, in one "
    "call. Do NOT use it to fetch, read, summarize, or search the content of a page (use a web "
    "fetch or search tool instead). Do NOT use it to classify why a site is blocking you or "
    "how to route around a paywall, login wall, CAPTCHA, or bot wall (use classify_wall / "
    "Wall Radar instead). Do NOT use it for image or media rights, licensing, or provenance "
    "questions (use prove_rights / Rights & Provenance Pack instead). Parameters: provide "
    "exactly one of document_text (the document's full text), document_path (path to a "
    "markdown/text file), or urls (an explicit array of URL strings). Returns structured "
    "JSON. Limits: it checks whether URLs resolve, not whether a page's content supports the "
    "claim citing it; blocked means the server refused the check and the page may still "
    "exist; a check that cannot complete is reported as blocked or unreachable, never as live."
)

REVISIONS = [
    {"revision": 0, "note": "Description as originally listed (listing.md/listing.json).",
     "description": REV0},
    # Revisions 1 and 2 are appended ONLY if the kill-line rule triggers
    # (near-zero selection). See findability-report.md.
]

# ---------------------------------------------------------------- methods
STOPWORDS = set(
    "a an the this that these those i you it its is are was were be been to of in on for "
    "and or with before after me my your our their he she we they do does not no any all "
    "every each one can could should would will just so as at by from into out over under "
    "about when what which who how why if then than too very".split())


def tokens(text):
    out = []
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        if tok in STOPWORDS:
            continue
        if len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss"):
            tok = tok[:-1]  # crude plural fold: links->link, urls stays via 'url' group below
        out.append(tok)
    return out


def tfidf_rank(task, docs):
    """docs: {name: text}. Returns names sorted by cosine similarity desc."""
    doc_tokens = {name: tokens(text) for name, text in docs.items()}
    n = len(docs)
    df = Counter()
    for toks in doc_tokens.values():
        for t in set(toks):
            df[t] += 1
    idf = {t: math.log((n + 1) / (c + 1)) + 1.0 for t, c in df.items()}

    def vec(toks):
        tf = Counter(toks)
        return {t: (1 + math.log(c)) * idf.get(t, 1.0) for t, c in tf.items()}

    def cosine(a, b):
        common = set(a) & set(b)
        num = sum(a[t] * b[t] for t in common)
        na = math.sqrt(sum(v * v for v in a.values()))
        nb = math.sqrt(sum(v * v for v in b.values()))
        return num / (na * nb) if na and nb else 0.0

    qv = vec(tokens(task))
    scored = [(name, cosine(qv, vec(toks))) for name, toks in doc_tokens.items()]
    scored.sort(key=lambda x: (-x[1], x[0]))
    return [name for name, _ in scored]


CONCEPT_GROUPS = {
    "verify_action": {"check", "verify", "validate", "audit", "confirm", "test", "scan", "inspect"},
    "link_object": {"link", "url", "citation", "reference", "source", "hyperlink"},
    "dead_state": {"dead", "broken", "404", "gone", "missing", "invalid", "hallucinated",
                   "invented", "fake", "redirect", "moved", "resolve", "resolves"},
    "document_object": {"document", "draft", "report", "memo", "paper", "article", "brief", "text"},
    "delivery_moment": {"before", "send", "publish", "deliver", "hand"},
}
GROUP_WEIGHTS = {"verify_action": 1.0, "link_object": 2.0, "dead_state": 2.0,
                 "document_object": 1.0, "delivery_moment": 0.5}


def concept_rank(task, docs):
    """Semantic-keyword proxy: concept-group co-presence + token overlap."""
    task_toks = set(tokens(task))
    task_groups = {g for g, members in CONCEPT_GROUPS.items() if task_toks & members}
    scored = []
    for name, text in docs.items():
        dtoks = set(tokens(text))
        score = sum(GROUP_WEIGHTS[g] for g in task_groups
                    if dtoks & CONCEPT_GROUPS[g])
        score += 0.05 * len(task_toks & dtoks)  # small exact-overlap tiebreak
        scored.append((name, score))
    scored.sort(key=lambda x: (-x[1], x[0]))
    return [name for name, _ in scored]


METHODS = {"tfidf_cosine": tfidf_rank, "concept_keyword_proxy": concept_rank}


def evaluate(description):
    docs = dict(CATALOG)
    docs[TARGET] = "check_citations Citation Doctor: " + description
    out = {"catalog_size": len(docs), "methods": {}}
    for mname, fn in METHODS.items():
        per_task = []
        top1 = top3 = 0
        for task in MATCHED_TASKS:
            ranking = fn(task, docs)
            rank = ranking.index(TARGET) + 1
            per_task.append({"task": task, "rank_of_check_citations": rank,
                             "top3": ranking[:3]})
            top1 += rank == 1
            top3 += rank <= 3
        d_top1 = d_top3 = 0
        for task in DISTRACTOR_TASKS:
            ranking = fn(task, docs)
            rank = ranking.index(TARGET) + 1
            d_top1 += rank == 1
            d_top3 += rank <= 3
        out["methods"][mname] = {
            "matched_top1_rate": round(top1 / len(MATCHED_TASKS), 3),
            "matched_top3_rate": round(top3 / len(MATCHED_TASKS), 3),
            "distractor_top1_rate": round(d_top1 / len(DISTRACTOR_TASKS), 3),
            "distractor_top3_rate": round(d_top3 / len(DISTRACTOR_TASKS), 3),
            "per_task": per_task,
        }
    rates = [out["methods"][m]["matched_top3_rate"] for m in METHODS]
    out["mean_matched_top3_rate"] = round(sum(rates) / len(rates), 3)
    out["near_zero"] = out["mean_matched_top3_rate"] < 0.20
    return out


def main():
    results = {
        "test": "Widget Shop Test 1 — findability, LOCAL SIMULATION ONLY",
        "honesty_note": ("Not live registry retrieval. sentence-transformers and "
                         "sklearn are unavailable in this environment (verified "
                         "2026-12-14); methods are TF-IDF cosine (stdlib) and a "
                         "hand-built concept-keyword proxy. Neither is an embedding "
                         "model; results are a proxy signal only."),
        "matched_tasks": len(MATCHED_TASKS),
        "distractor_tasks": len(DISTRACTOR_TASKS),
        "near_zero_definition": "mean matched top-3 selection rate across both methods < 0.20",
        "kill_line": ("Framework Test 1: after two description revisions, if selection "
                      "stays near zero, STOP and mark the workstream KILLED."),
        "revisions_run": [],
    }
    for rev in REVISIONS:
        ev = evaluate(rev["description"])
        ev["revision"] = rev["revision"]
        ev["revision_note"] = rev["note"]
        ev["description"] = rev["description"]
        results["revisions_run"].append(ev)
        print(f"rev {rev['revision']}: " + ", ".join(
            f"{m} top1={ev['methods'][m]['matched_top1_rate']} "
            f"top3={ev['methods'][m]['matched_top3_rate']}"
            for m in METHODS) + f" | mean top3={ev['mean_matched_top3_rate']} "
            f"near_zero={ev['near_zero']}")
    last = results["revisions_run"][-1]
    if last["near_zero"] and last["revision"] >= 2:
        results["kill_line_status"] = "KILLED — near-zero selection after two revisions"
    elif last["near_zero"]:
        results["kill_line_status"] = ("NOT YET DECIDED — near zero at revision "
                                        f"{last['revision']}; revision(s) remain")
    else:
        results["kill_line_status"] = "NOT HIT — selection is not near zero"
    with open(os.path.join(HERE, "findability-results.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")
    print(results["kill_line_status"])


if __name__ == "__main__":
    main()
