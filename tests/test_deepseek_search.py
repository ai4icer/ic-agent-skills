"""Offline tests for skills/deepseek-search/scripts/ds_search.py.

The script merged in from the former deepseek-search-skill repo without
its test suite; these cover the spend/privacy gates and result
normalization. No network, no API key, nothing spent.
"""
import contextlib
import importlib.util
import io
import os
import pathlib
import unittest
from unittest import mock

_SCRIPT = (pathlib.Path(__file__).resolve().parent.parent
           / "skills" / "deepseek-search" / "scripts" / "ds_search.py")
_spec = importlib.util.spec_from_file_location("ds_search", _SCRIPT)
ds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ds)


class TestBuildRequestBody(unittest.TestCase):
    def test_never_sends_ori_question(self):
        body = ds.build_request_body("  PLL jitter  ", 5)
        self.assertEqual(body, {"query": "PLL jitter", "count": 5,
                                "need_content": False})

    def test_bad_query_and_count_fail_fast(self):
        for query, count in [("", 5), ("   ", 5), (None, 5),
                             ("q", 0), ("q", 51), ("q", True), ("q", 2.5)]:
            with self.assertRaises(ValueError):
                ds.build_request_body(query, count)


class TestParseResults(unittest.TestCase):
    def test_dedupe_and_credential_drop(self):
        payload = {"results": [
            {"title": " A\n B ", "url": "https://Example.com/x/?utm_a=1#f"},
            {"title": "dup", "url": "https://example.com/x"},
            {"title": "cred", "url": "https://user:pass@example.com/y"},
            {"title": "ftp", "url": "ftp://example.com/z"},
            {"title": "keep", "url": "https://example.com/p?page=2"},
        ]}
        out = ds.parse_results(payload)
        self.assertEqual([r["title"] for r in out], ["A B", "keep"])
        self.assertEqual(out[0]["date"], None)

    def test_bad_shape_and_invisible_url(self):
        with self.assertRaises(ValueError):
            ds.parse_results({"nope": []})
        out = ds.parse_results({"results": [
            {"title": "x", "url": "https://example.com/\x1b[31mred"}]})
        self.assertEqual(out, [])


class TestSpendGate(unittest.TestCase):
    def _main(self, argv, env):
        with mock.patch.dict(os.environ, env, clear=False):
            if "DEEPSEEK_API_KEY" not in env:
                os.environ.pop("DEEPSEEK_API_KEY", None)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), \
                    contextlib.redirect_stderr(io.StringIO()):
                code = ds.main(argv)
            return code, buf.getvalue()

    def test_dry_run_needs_no_key_and_spends_nothing(self):
        code, out = self._main(["--dry-run", "query"], {})
        self.assertEqual(code, 0)
        self.assertIn("nothing spent", out)
        self.assertNotIn("ori_question\":", out)

    def test_real_call_refused_without_yes_spend(self):
        code, _ = self._main(["query"], {"DEEPSEEK_API_KEY": "test-key"})
        self.assertEqual(code, 3)

    def test_check_reports_readiness_only(self):
        code, out = self._main(["--check"], {})
        self.assertEqual(code, 0)
        self.assertIn("api_key_present: False", out)


if __name__ == "__main__":
    unittest.main()
