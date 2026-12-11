"""Unit tests for the Squadwright gate scripts. Run: python3 -m unittest discover -s squadwright/tests"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = os.path.join(ROOT, "scripts", "ux_gate.py")
GUARD = os.path.join(ROOT, "scripts", "check_guard.py")
BUDGETS = os.path.join(ROOT, "templates", "ux-budgets.json")
EXAMPLE = os.path.join(ROOT, "templates", "ux-metrics.example.json")


def run(cmd, cwd=None):
    r = subprocess.run([sys.executable, *cmd], capture_output=True, text=True, cwd=cwd)
    return r.returncode, r.stdout


def load_budgets():
    with open(BUDGETS) as f:
        return json.load(f)


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(data if isinstance(data, str) else json.dumps(data))


def metrics(**over):
    m = {
        "sprint": "02",
        "measured_by": "ux-test-engineer",
        "journeys": [{"name": "Book", "core": True, "clicks": 3, "keystrokes": 20,
                      "scrolls": 0, "time_to_value_s": 40, "max_fields_in_step": 2,
                      "a11y_critical": 0, "dead_ends": 0}],
        "screens": [{"name": "Book", "primary_actions": 1, "primary_action_above_fold": True,
                     "words_above_fold": 60}],
    }
    m.update(over)
    return m


class UxGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.src = os.path.join(self.d, "src")
        write(os.path.join(self.src, "a.ts"), "x")
        past = time.time() - 100
        os.utime(os.path.join(self.src, "a.ts"), (past, past))
        self.m = os.path.join(self.d, "m.json")
        self.a = os.path.join(self.d, "a.json")

    def tearDown(self):
        self.tmp.cleanup()

    def gate(self, m, attention=None, budgets=BUDGETS, extra=()):
        write(self.m, m)
        args = [GATE, budgets, self.m]
        if attention is not None:
            write(self.a, attention)
            t = time.time() + 5
            os.utime(self.a, (t, t))
            args += ["--attention", self.a]
        return run(args + list(extra))

    def sprint(self, m, attention={"screens": []}, budgets=BUDGETS):
        return self.gate(m, attention, budgets, ["--src", self.src])

    def test_template_example_passes_as_baseline(self):
        self.assertEqual(run([GATE, BUDGETS, EXAMPLE, "--baseline"])[0], 0)

    def test_trusted_sprint_passes(self):
        code, out = self.sprint(metrics())
        self.assertEqual(code, 0, out)

    def test_over_budget_fails(self):
        m = metrics()
        m["journeys"][0]["clicks"] = 5
        code, out = self.sprint(m)
        self.assertEqual(code, 1, out)
        self.assertIn("clicks = 5", out)

    def test_developer_generated_metrics_rejected(self):
        m = metrics()
        del m["measured_by"]
        code, out = self.sprint(m)
        self.assertEqual(code, 2, out)
        self.assertIn("not written by the ux-test-engineer", out)

    def test_missing_attention_rejected_in_sprint(self):
        code, out = self.gate(metrics(), None, extra=["--src", self.src])
        self.assertEqual(code, 2, out)
        self.assertIn("no --attention", out)

    def test_missing_src_rejected_in_sprint(self):
        code, out = self.gate(metrics(), {"screens": []})
        self.assertEqual(code, 2, out)

    def test_code_newer_than_metrics_rejected(self):
        write(self.m, metrics())
        write(self.a, {"screens": []})
        t = time.time() + 50
        os.utime(os.path.join(self.src, "a.ts"), (t, t))
        code, out = run([GATE, BUDGETS, self.m, "--attention", self.a, "--src", self.src])
        self.assertEqual(code, 2, out)
        self.assertIn("code changed after the measurement", out)

    def test_stale_attention_rejected(self):
        write(self.a, {"screens": []})
        past = time.time() - 50
        os.utime(self.a, (past, past))
        write(self.m, metrics())
        code, out = run([GATE, BUDGETS, self.m, "--attention", self.a, "--src", self.src])
        self.assertEqual(code, 2, out)
        self.assertIn("older than", out)

    def test_screens_merged_by_name_analyst_wins(self):
        m = metrics()
        m["screens"][0]["primary_actions"] = 8
        code, out = self.sprint(m, {"screens": [{"name": "Book", "primary_actions": 1}]})
        self.assertEqual(code, 0, out)
        self.assertIn("tester=8 analyst=1", out)
        self.assertEqual(out.count("OVER"), 0)

    def test_scrolls_and_fold_checked(self):
        m = metrics()
        m["journeys"][0]["scrolls"] = 2
        m["screens"][0]["primary_action_above_fold"] = False
        code, out = self.sprint(m)
        self.assertEqual(code, 1, out)
        self.assertIn("scrolls = 2", out)
        self.assertIn("primary_action_above_fold = false", out)

    def test_exception_honoured_then_expires(self):
        b = load_budgets()
        b["exceptions"] = [{"name": "Book", "metric": "primary_actions", "max": 2,
                            "decision": "D-12", "expires_sprint": "02"}]
        bp = os.path.join(self.d, "b.json")
        write(bp, b)
        m = metrics()
        m["screens"][0]["primary_actions"] = 2
        code, out = self.sprint(m, budgets=bp)
        self.assertEqual(code, 0, out)
        self.assertIn("EXCEPT", out)
        m["sprint"] = "sprint-03"
        code, out = self.sprint(m, budgets=bp)
        self.assertEqual(code, 1, out)
        self.assertIn("expired", out)

    def test_exception_without_decision_ignored(self):
        b = load_budgets()
        b["exceptions"] = [{"name": "Book", "metric": "primary_actions", "max": 2}]
        bp = os.path.join(self.d, "b.json")
        write(bp, b)
        m = metrics()
        m["screens"][0]["primary_actions"] = 2
        code, out = self.sprint(m, budgets=bp)
        self.assertEqual(code, 1, out)

    def test_no_core_journey_is_missing(self):
        m = metrics()
        m["journeys"][0]["core"] = False
        code, out = self.sprint(m)
        self.assertEqual(code, 2, out)


class CheckGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.git("init", "-q")
        write(os.path.join(self.d, "tests", "book.spec.ts"),
              "test('books', async () => {\n  expect(clicks).toBe(3);\n  expect(scrolls).toBe(0);\n});\n")
        write(os.path.join(self.d, "tests", "old.test.ts"), "test('x', () => expect(1).toBe(1));\n")
        write(os.path.join(self.d, "src", "a.ts"), "export const a = 1;\n")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "base")
        self.base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.d,
                                   capture_output=True, text=True).stdout.strip()

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.d, check=True, capture_output=True)

    def guard(self):
        return run([GUARD, self.base], cwd=self.d)

    def test_clean_tree_passes(self):
        self.assertEqual(self.guard()[0], 0)

    def test_stricter_rewrite_passes(self):
        write(os.path.join(self.d, "tests", "book.spec.ts"),
              "test('books', async () => {\n  expect(clicks).toBe(3);\n  expect(scrolls).toBe(0);\n  expect(fields).toBe(2);\n});\n")
        self.assertEqual(self.guard()[0], 0)

    def test_deleted_test_file_flagged(self):
        os.remove(os.path.join(self.d, "tests", "old.test.ts"))
        code, out = self.guard()
        self.assertEqual(code, 1)
        self.assertIn("test file deleted", out)

    def test_removed_assertion_flagged(self):
        write(os.path.join(self.d, "tests", "book.spec.ts"),
              "test('books', async () => {\n  expect(clicks).toBe(3);\n});\n")
        code, out = self.guard()
        self.assertEqual(code, 1)
        self.assertIn("assertion line(s) removed", out)

    def test_runtime_skip_flagged_once(self):
        with open(os.path.join(self.d, "tests", "book.spec.ts"), "a") as f:
            f.write("test.skip(isClosedDay, 'shop closed');\n")
        code, out = self.guard()
        self.assertEqual(code, 1)
        self.assertEqual(out.count("book.spec.ts:"), 1, out)

    def test_only_flagged(self):
        with open(os.path.join(self.d, "tests", "book.spec.ts"), "a") as f:
            f.write("test.only('focus', () => {});\n")
        code, out = self.guard()
        self.assertEqual(code, 1)
        self.assertIn(".only", out)

    def test_lint_and_type_suppression_flagged(self):
        write(os.path.join(self.d, "src", "a.ts"),
              "// eslint-disable-next-line\nexport const a: any = 1; // @ts-ignore\n")
        code, out = self.guard()
        self.assertEqual(code, 1)
        self.assertIn("lint or type rule disabled", out)
        self.assertIn("type check suppressed", out)

    def test_axe_rule_disabled_flagged(self):
        with open(os.path.join(self.d, "tests", "book.spec.ts"), "a") as f:
            f.write("const r = await new AxeBuilder({ page }).disableRules(['meta-refresh']).analyze();\n")
        code, out = self.guard()
        self.assertEqual(code, 1)
        self.assertIn("accessibility", out)

    def test_new_untracked_lint_config_flagged(self):
        write(os.path.join(self.d, "biome.json"), "{}")
        code, out = self.guard()
        self.assertEqual(code, 1)
        self.assertIn("biome.json", out)


if __name__ == "__main__":
    unittest.main()
