#!/usr/bin/env python3
"""Squadwright UX budget gate.

Compares a sprint's measured UX metrics with the project's budgets and exits
non-zero if any budget is broken, so a sprint cannot close over budget.

Usage (build sprint):
  python3 ux_gate.py <budgets.json> <ux-metrics.json> --attention <attention.json> --src <code dir>
Usage (onboarding baseline, informational):
  python3 ux_gate.py <budgets.json> <ux-metrics.json> --baseline [--attention <attention.json>]

Trust checks (exit 2 when they fail):
- ux-metrics.json must say "measured_by": "ux-test-engineer" (numbers from a
  developer's test run do not count).
- With --src, the metrics must be newer than every file under that directory
  (no code changes after the measurement).
- In a build sprint the attention file is required and must be newer than the
  metrics.

Budget exceptions approved at a decision gate live in budgets.json "exceptions":
  {"name": "Book", "metric": "primary_actions", "max": 2,
   "decision": "D-12", "expires_sprint": "03"}

Screens that appear in both files are merged by name: for each metric, the
attention analyst's value is used (it applies the counting rules with
judgement), and any disagreement with the tester's value is reported.

Exit codes: 0 = pass, 1 = over budget, 2 = bad, missing or stale input.
"""
import json
import os
import re
import sys

SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "coverage", "__pycache__", ".venv", "venv"}

# journey metric -> (budget key, applies to "core" journeys or "all")
JOURNEY_CHECKS = [
    ("clicks", "max_clicks_core_task", "core"),
    ("keystrokes", "max_keystrokes_core_task", "core"),
    ("scrolls", "max_scrolls_core_task", "core"),
    ("time_to_value_s", "max_time_to_first_value_s", "core"),
    ("max_fields_in_step", "max_fields_per_step", "all"),
    ("a11y_critical", "max_a11y_critical", "all"),
    ("dead_ends", "max_dead_ends", "all"),
]
SCREEN_CHECKS = [
    ("primary_actions", "max_primary_actions_per_screen"),
    ("words_above_fold", "max_words_above_fold"),
]
# screen metric that must be true when the budget flag is true
SCREEN_BOOL_CHECKS = [
    ("primary_action_above_fold", "require_primary_action_above_fold"),
]
REQUIRED_CORE = ["clicks", "keystrokes", "time_to_value_s"]


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: cannot read {path}: {e}")
        sys.exit(2)


def newest_mtime(root):
    newest, newest_path = 0.0, None
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for f in filenames:
            path = os.path.join(dirpath, f)
            try:
                m = os.path.getmtime(path)
            except OSError:
                continue
            if m > newest:
                newest, newest_path = m, path
    return newest, newest_path


def sprint_num(v):
    m = re.search(r"(\d+)\s*$", str(v))
    return int(m.group(1)) if m else None


def active_exceptions(budgets, sprint):
    """Return {(name, metric): (max, decision)} for exceptions that have not expired."""
    out, notes = {}, []
    current = sprint_num(sprint) if sprint is not None else None
    for e in budgets.get("exceptions", []):
        key = (e.get("name"), e.get("metric"))
        exp = sprint_num(e.get("expires_sprint")) if e.get("expires_sprint") is not None else None
        if not e.get("decision"):
            notes.append(f"exception {key} ignored: no decision reference")
            continue
        if exp is not None and current is not None and current > exp:
            notes.append(f"exception {key} expired after sprint {e.get('expires_sprint')} ({e.get('decision')})")
            continue
        out[key] = (e.get("max"), e.get("decision"))
    return out, notes


def merge_screens(tester, attention):
    """Merge screen lists by name. Attention values win; differences are noted."""
    merged, notes, order = {}, [], []
    for s in tester:
        name = s.get("name", "<unnamed screen>")
        if name not in merged:
            order.append(name)
            merged[name] = {}
        merged[name].update(s)
    for s in attention:
        name = s.get("name", "<unnamed screen>")
        if name not in merged:
            order.append(name)
            merged[name] = {}
        for k, v in s.items():
            if k == "name":
                continue
            old = merged[name].get(k)
            if old is not None and old != v:
                notes.append(f"{name}: {k} tester={old} analyst={v} (using analyst)")
            merged[name][k] = v
        merged[name]["name"] = name
    return [merged[n] for n in order], notes


def main(argv):
    def take(flag):
        nonlocal argv
        if flag not in argv:
            return None
        i = argv.index(flag)
        if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
            print(f"ERROR: {flag} needs a path")
            sys.exit(2)
        val = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
        return val

    attention_path = take("--attention")
    src_dir = take("--src")
    baseline = "--baseline" in argv
    args = [a for a in argv if not a.startswith("--")]
    if len(args) < 2:
        print(__doc__)
        return 2

    budgets = load(args[0])
    metrics = load(args[1])
    trust = []
    if metrics.get("measured_by") != "ux-test-engineer":
        trust.append('metrics not written by the ux-test-engineer ("measured_by" missing or '
                     f'"{metrics.get("measured_by")}"): developer test output does not count')
    if src_dir:
        newest, newest_path = newest_mtime(src_dir)
        if newest > os.path.getmtime(args[1]):
            trust.append(f"code changed after the measurement ({newest_path}): re-test")
    elif not baseline:
        trust.append("no --src given: cannot prove the metrics are newer than the code")
    attention_screens = []
    if attention_path:
        attention_screens = load(attention_path).get("screens", [])
        if os.path.getmtime(attention_path) < os.path.getmtime(args[1]):
            trust.append(f"{attention_path} is older than {args[1]}: re-run the attention "
                         "analyst on the changed screens")
    elif not baseline:
        trust.append("no --attention file: the attention analyst has not checked this sprint")
    exceptions, exception_notes = active_exceptions(budgets, metrics.get("sprint"))

    screens, disagreements = merge_screens(metrics.get("screens", []), attention_screens)
    journeys = metrics.get("journeys", [])
    failures, missing, rows = [], [], 0

    if not any(j.get("core") for j in journeys):
        missing.append("no journey is marked core: true")
    missing += trust
    used_exceptions = []

    def limit(name, key, budget_key):
        if (name, key) in exceptions:
            mx, dec = exceptions[(name, key)]
            used_exceptions.append(f"{name}: {key} allowed up to {mx} ({dec})")
            return mx
        return budgets[budget_key]

    for j in journeys:
        name = j.get("name", "<unnamed journey>")
        if j.get("core"):
            missing += [f"{name}: missing '{k}'" for k in REQUIRED_CORE if k not in j]
        for key, budget_key, scope in JOURNEY_CHECKS:
            if scope == "core" and not j.get("core"):
                continue
            if key in j and budget_key in budgets:
                rows += 1
                lim = limit(name, key, budget_key)
                if j[key] > lim:
                    failures.append(f"{name}: {key} = {j[key]} (budget {lim})")

    for s in screens:
        name = s.get("name", "<unnamed screen>")
        for key, budget_key in SCREEN_CHECKS:
            if key in s and budget_key in budgets:
                rows += 1
                lim = limit(name, key, budget_key)
                if s[key] > lim:
                    failures.append(f"{name}: {key} = {s[key]} (budget {lim})")
        for key, budget_key in SCREEN_BOOL_CHECKS:
            if budgets.get(budget_key) and key in s:
                rows += 1
                if not s[key]:
                    failures.append(f"{name}: {key} = false (required)")

    mode = "baseline (informational)" if baseline else "sprint gate"
    print(f"UX gate [{mode}]: {rows} checks, {len(failures)} over budget, {len(missing)} missing, stale or untrusted")
    for n in exception_notes:
        print(f"  NOTE     {n}")
    for u in sorted(set(used_exceptions)):
        print(f"  EXCEPT   {u}")
    for d in disagreements:
        print(f"  NOTE     {d}")
    for m in missing:
        print(f"  MISSING  {m}")
    for f in failures:
        print(f"  OVER     {f}")
    if missing:
        return 2
    if failures:
        return 1
    print("  PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
