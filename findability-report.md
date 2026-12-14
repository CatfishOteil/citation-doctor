# Findability Report — Citation Doctor (`check_citations`)

**Widget Shop Test 1, local simulation only. Dec 14, 2026.**

## What this is — and is not

This is a **local simulation**, not live registry retrieval. Nothing was
posted to any registry, no agent platform was driven, and no external
service was involved. The framework's Test 1 as written (list on real
registries, drive scripted agent tasks on ≥2 platforms) remains **unrun**;
this simulation is a cheap proxy for its selection half, run under the
slow-motion / no-external-signups constraint of this workstream.

## Method (stated honestly)

Two offline proxies for the selection mechanisms Scout 2 documented
(in-context description matching; embedding-retrieval shortlisting):

1. **TF-IDF cosine** (stdlib implementation in `findability_test.py`):
   task text vs. each tool's name + description, over a fixed 13-tool
   catalog (Citation Doctor + 12 plausible competitors, neighbors, and
   unrelated tools: two generic link checkers, an SEO audit tool, a URL
   status API, a web fetcher, Wall Radar, Rights & Provenance Pack, a
   reference manager, a plagiarism scanner, an uptime monitor, a
   scheduler, an image search, a summarizer).
2. **Concept-keyword proxy**: hand-built synonym groups (verify-action,
   link/citation object, dead/broken state, document object, delivery
   moment); a group scores when task and description share any member.
   **This is not an embedding model.** `sentence-transformers` and
   `sklearn` are not installed in this environment (verified 2026-12-14),
   and no embedding result is claimed anywhere in this report.

Tasks: 10 matched prompts whose sub-goal is citation/link checking
(varied wording) + 6 distractor tasks (wall classification, image search,
scheduling, rights, summarization, page fetching). Full data:
`findability-results.json`. "Near zero" was defined in advance as mean
matched top-3 rate across both methods < 0.20.

## Results — Revision 0 (the listing description as written)

| Method | Matched top-1 | Matched top-3 | Distractor top-1 | Distractor top-3 |
|---|---|---|---|---|
| TF-IDF cosine | 0.70 | 0.90 | 0.00 | 0.33 |
| Concept-keyword proxy | 1.00 | 1.00 | 0.50 | 1.00 |
| **Mean matched top-3** | | **0.95** | | |

Selection is nowhere near zero at Revision 0, so **no description
revisions were triggered** (the framework permits revisions only against
a near-zero result; revising a passing description would be churn, not
testing). Revisions used: 0 of 2 allowed.

Weakest matched task under TF-IDF: "I cited a bunch of sources in this
memo; make sure none of the links are 404s before it goes out" ranked
`check_citations` 5th, behind the generic SEO link checkers — the
site-crawler framing competes hardest exactly where the task says
"sources/links/404" without the word "document/citation" nearby. Noted
for any future live-test watch; not a revision trigger under the kill
line as written.

## Caveat on the concept-keyword proxy

Its matched-task scores are perfect but its precision is poor: it also
puts `check_citations` in the top-3 for **all six** distractor tasks
(top-1 for half of them), because coarse concept groups fire on words
like "check" in unrelated tasks ("Check its license"). Treat its matched
rates as an upper bound with weak discrimination. The TF-IDF method is
the more informative of the two proxies here (distractor top-1 = 0.00).

## Kill-line status (Test 1)

**Not hit — on the local simulation.** Mean matched top-3 selection rate
0.95 vs. the near-zero line of < 0.20, at Revision 0, with zero of two
permitted revisions used.

**Partially measurable, with the gap named:** the simulation measures
description-vs-task similarity in a 13-tool catalog. It does **not**
measure (a) real embedding retrieval at registry scale (31–70+ blurred
candidates is where Scout 2 says selection failures begin), (b) any
actual platform's in-context selection, or (c) retrieval from a live
registry, which this workstream was forbidden to touch. Test 1's live
form remains open and is the honest next step if the shop proceeds.
