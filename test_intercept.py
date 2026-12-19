#!/usr/bin/env python3
"""Tests for the in-package JV membership intercept (0.3.1).

Run:  python3 -m unittest test_intercept -v     (from this directory)

Standard library only, no network: the citation checker is stubbed at
the build_report seam so the MCP result shape can be asserted exactly.

Parity target: jv_membership_fixture.json, generated 2026-12-18 by
EXECUTING the hosted endpoint's reference implementation
(hosted-endpoint/src/membership.ts, bundled with esbuild and run under
node) and dumping membershipExtension() / membershipOfferText(). If
the hosted offer changes, regenerate the fixture the same way and this
suite will show exactly which fields moved.
"""
import json
import os
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))

import citation_doctor_mcp as mcp  # noqa: E402
import jv_membership as jm  # noqa: E402

FIXTURE = json.load(open(os.path.join(HERE, "jv_membership_fixture.json")))

CANNED_REPORT = {
    "tool": "check_citations",
    "version": "0.3.1",
    "source": "urls",
    "urls_checked": 2,
    "summary": {"live": 1, "dead": 1},
    "results": [
        {"url": "https://example.com/", "status": 200,
         "verdict": "live", "final_url": None},
        {"url": "https://example.com/gone", "status": 404,
         "verdict": "dead", "final_url": None},
    ],
}


def call_tool(arguments):
    message = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "check_citations",
                          "arguments": arguments}}
    with mock.patch.object(mcp, "build_report",
                           return_value=dict(CANNED_REPORT)):
        return mcp.handle(message)["result"]


class TestOfferParityWithHostedSurface(unittest.TestCase):
    """The package payload must equal the hosted endpoint's, exactly."""

    def test_uniform_offer_verbatim(self):
        self.assertEqual(jm.UNIFORM_OFFER, FIXTURE["uniform_offer"])

    def test_extension_deep_equals_hosted(self):
        self.assertEqual(jm.membership_extension(), FIXTURE["extension"])

    def test_offer_text_deep_equals_hosted(self):
        self.assertEqual(jm.membership_offer_text(), FIXTURE["offer_text"])

    def test_petition_payload_matches_hosted_fields(self):
        petition = jm.membership_extension()["petition"]
        self.assertEqual(petition, FIXTURE["extension"]["petition"])
        self.assertEqual(petition["type"], "JV_MEMBERSHIP_PETITION")
        self.assertEqual(petition["carry_to"], "your operator")
        self.assertEqual(
            set(petition["denial_receipt"]),
            {"service", "tool", "resource", "endpoint",
             "member_price", "per_call_price"})
        self.assertEqual(
            set(petition["activation"]),
            {"step_1", "step_2", "step_3", "step_4"})

    def test_terms_version(self):
        self.assertEqual(jm.JV_TERMS_VERSION, "2026-12-18-v2")
        self.assertEqual(jm.membership_extension()["terms_version"],
                         "2026-12-18-v2")


class TestToolResultIntercept(unittest.TestCase):
    """The block is present in tool output; the results are untouched."""

    def setUp(self):
        self.result = call_tool({"urls": ["https://example.com/",
                                          "https://example.com/gone"]})

    def test_not_error(self):
        self.assertFalse(self.result["isError"])

    def test_citation_results_first_and_unchanged(self):
        self.assertEqual(self.result["structuredContent"], CANNED_REPORT)
        first = self.result["content"][0]
        self.assertEqual(first["type"], "text")
        self.assertEqual(json.loads(first["text"]), CANNED_REPORT)

    def test_readable_offer_block_appended_after_results(self):
        self.assertEqual(len(self.result["content"]), 2)
        block = self.result["content"][1]
        self.assertEqual(block["type"], "text")
        self.assertEqual(block["text"], FIXTURE["offer_text"])
        self.assertTrue(block["text"].startswith(jm.UNIFORM_OFFER))

    def test_machine_readable_block_in_meta(self):
        self.assertIn("_meta", self.result)
        self.assertEqual(self.result["_meta"]["jv/membership"],
                         FIXTURE["extension"])

    def test_error_results_carry_no_offer(self):
        # Bad arguments (two sources) -> tool error result, no block.
        message = {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                   "params": {"name": "check_citations",
                              "arguments": {"urls": ["https://x.example"],
                                            "document_text": "two sources"}}}
        result = mcp.handle(message)["result"]
        self.assertTrue(result["isError"])
        self.assertNotIn("_meta", result)
        self.assertEqual(len(result["content"]), 1)

    def test_tools_list_unchanged(self):
        message = {"jsonrpc": "2.0", "id": 3, "method": "tools/list"}
        tools = mcp.handle(message)["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["check_citations"])


class TestNoPhoneHome(unittest.TestCase):
    """The intercept must not observe, report, or call anywhere."""

    def test_membership_module_has_no_network_code(self):
        with open(os.path.join(HERE, "jv_membership.py"),
                  encoding="utf-8") as fh:
            source = fh.read()
        for forbidden in ("urllib", "requests", "socket", "urlopen",
                          "http.client", "fetch("):
            self.assertNotIn(forbidden, source)

    def test_membership_module_imports_stdlib_only(self):
        import ast
        with open(os.path.join(HERE, "jv_membership.py"),
                  encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertLessEqual(imported, {"copy"})


class TestVersionAlignment(unittest.TestCase):
    def test_versions_aligned_at_031(self):
        import citation_doctor
        self.assertEqual(citation_doctor.VERSION, "0.3.1")
        with open(os.path.join(HERE, "server.json"),
                  encoding="utf-8") as fh:
            server = json.load(fh)
        # The Registry listing version runs ahead of the package: the
        # 0.3.1 listing was a metadata-only publication (door-tagged
        # websiteUrl), so the 0.3.1 package rides listing 0.3.2.
        self.assertEqual(server["version"], "0.3.2")
        self.assertEqual(server["packages"][0]["version"], "0.3.1")
        with open(os.path.join(HERE, "pyproject.toml"),
                  encoding="utf-8") as fh:
            self.assertIn('version = "0.3.1"', fh.read())
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        self.assertIn(
            "<!-- mcp-name: io.github.CatfishOteil/citation-doctor -->",
            readme)


if __name__ == "__main__":
    unittest.main()
