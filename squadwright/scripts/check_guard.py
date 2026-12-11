#!/usr/bin/env python3
"""Squadwright check guard: finds checks that were weakened in a sprint.

Scans the git diff between a base commit and the working tree for signs that
tests, assertions, lint, type or accessibility checks were removed, skipped or
loosened. Every hit must be explained and approved at a decision gate before
the sprint closes; legitimate changes (a test rewritten more strictly) are
fine once the Architect has looked at them.

Usage:
  python3 check_guard.py <base-commit>        # e.g. the previous sprint's commit
Exit codes: 0 = nothing found, 1 = findings to review, 2 = git error.
"""
import re
import subprocess
import sys

TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|e2e|spec)(/|$)|\.(test|spec)\.[a-z]+$|_test\.(py|go)$|(^|/)test_[^/]+\.py$")
CONFIG_PATH = re.compile(r"(eslint|biome|tsconfig|vitest|jest|playwright|pytest|ruff|mypy|\.dependency-cruiser|setup\.cfg|pyproject)[^/]*$")

# added lines that skip, focus or silence checks
ADDED_PATTERNS = [
    (r"\b(it|test|describe)\.(skip|todo|fixme)\b|\bx(it|describe)\(", "test skipped"),
    (r"\btest\.skip\(|\.skip\(\s*(true|!|[a-zA-Z])", "conditional or runtime skip"),
    (r"\b(it|test|describe)\.only\b|\bfit\(|\bfdescribe\(", "test focused with .only (others silently not run)"),
    (r"@pytest\.mark\.(skip|skipif|xfail)|pytest\.skip\(|unittest\.skip", "Python test skipped or expected to fail"),
    (r"t\.Skip\(", "Go test skipped"),
    (r"eslint-disable|biome-ignore|noqa\b|pylint:\s*disable|type:\s*ignore", "lint or type rule disabled inline"),
    (r"@ts-ignore|@ts-nocheck|@ts-expect-error", "type check suppressed"),
    (r"disableRules\(|\.exclude\(|withRules\(|rules\s*:\s*\{[^}]*enabled\s*:\s*false", "accessibility (axe) rule disabled"),
    (r"--no-verify|--passWithNoTests|--bail\s*=?\s*0", "test or hook run loosened"),
    (r"retries\s*:\s*[3-9]", "high retry count can hide flaky failures"),
]
# removed lines that held assertions
ASSERT_LINE = re.compile(r"\b(expect|assert\w*|should|toBe\w*|toEqual|toHave\w*|toMatch\w*|toThrow\w*|assert_\w+|self\.assert\w+|require\.\w+)\b")


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"ERROR: git {' '.join(args)}: {r.stderr.strip()}")
        sys.exit(2)
    return r.stdout


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    base = argv[0]
    findings = []

    # deleted test files
    for line in git("diff", "--name-status", base, "--").splitlines():
        parts = line.split("\t")
        status, path = parts[0], parts[-1]
        if status.startswith("D") and TEST_PATH.search(path):
            findings.append((path, "-", "test file deleted"))
        if status.startswith("R") and TEST_PATH.search(parts[1]) and not TEST_PATH.search(path):
            findings.append((path, "-", "test file moved out of the test folders"))

    diff = git("diff", "-U0", base, "--")
    path, lineno = None, 0
    removed_asserts, added_asserts = {}, {}
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
            continue
        if raw.startswith("--- "):
            continue
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)", raw)
        if m:
            lineno = int(m.group(1))
            continue
        if path is None:
            continue
        if raw.startswith("+"):
            text = raw[1:]
            for pat, label in ADDED_PATTERNS:
                if re.search(pat, text):
                    if label.startswith("lint") or label.startswith("type") or TEST_PATH.search(path) or CONFIG_PATH.search(path) or "axe" in label:
                        findings.append((path, lineno, f"{label}: {text.strip()[:100]}"))
                        break
            if TEST_PATH.search(path) and ASSERT_LINE.search(text):
                added_asserts[path] = added_asserts.get(path, 0) + 1
            lineno += 1
        elif raw.startswith("-"):
            text = raw[1:]
            if TEST_PATH.search(path) and ASSERT_LINE.search(text):
                removed_asserts[path] = removed_asserts.get(path, 0) + 1

    for p, n in sorted(removed_asserts.items()):
        added = added_asserts.get(p, 0)
        if n > added:
            findings.append((p, "-", f"net {n - added} assertion line(s) removed ({n} removed, {added} added): check nothing was weakened"))

    for p in git("ls-files", "--others", "--exclude-standard").splitlines():
        if CONFIG_PATH.search(p):
            findings.append((p, "-", "new untracked test/lint config: review its rules"))

    if not findings:
        print(f"Check guard: nothing weakened since {base}.")
        return 0
    print(f"Check guard: {len(findings)} item(s) to review since {base}:")
    for p, ln, msg in findings:
        print(f"  {p}:{ln}  {msg}")
    print("Each item needs an explanation from its author and the developer's approval at a decision gate,")
    print("or a revert. A stricter rewrite of a test is fine once reviewed.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
