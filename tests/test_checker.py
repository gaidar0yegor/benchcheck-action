import unittest
from pathlib import Path

from benchcheck import check_path, check_source
from benchcheck.__main__ import main

FIXTURES = Path(__file__).parent / "fixtures"


class TestFixtures(unittest.TestCase):
    def test_good_bench_passes(self):
        self.assertEqual(check_path(FIXTURES / "good_bench.py"), [])

    def test_bad_bench_flagged(self):
        rules = {f.rule for f in check_path(FIXTURES / "bad_bench.py")}
        self.assertTrue({"warmup", "cuda-sync", "correctness", "variance", "size"} <= rules)

    def test_non_bench_ignored(self):
        self.assertEqual(check_path(FIXTURES / "not_a_bench.py"), [])

    def test_cpu_bench_no_sync_rule(self):
        src = "import time\nt0=time.perf_counter()\nprint('bench', time.perf_counter()-t0)\n"
        rules = {f.rule for f in check_source(src)}
        self.assertNotIn("cuda-sync", rules)

    def test_no_speedup_no_size_rule(self):
        src = "import time\n# warmup\nassert True\nt=time.perf_counter()\nprint(t)\n"
        rules = {f.rule for f in check_source(src)}
        self.assertNotIn("size", rules)

    def test_syntax_error_is_finding(self):
        findings = check_source("def bench(:\n  speedup")
        self.assertEqual(findings[0].rule, "syntax")

    def test_annotation_format(self):
        f = check_path(FIXTURES / "bad_bench.py")[0]
        self.assertTrue(f.annotation().startswith(("::error ", "::warning ")))
        self.assertIn("title=benchcheck/", f.annotation())


class TestCLI(unittest.TestCase):
    def test_fail_on_error(self):
        self.assertEqual(main([str(FIXTURES / "bad_bench.py")]), 1)

    def test_fail_on_never(self):
        self.assertEqual(main([str(FIXTURES / "bad_bench.py"), "--fail-on", "never"]), 0)

    def test_good_passes_cli(self):
        self.assertEqual(main([str(FIXTURES / "good_bench.py"), "--fail-on", "warning"]), 0)


if __name__ == "__main__":
    unittest.main()
