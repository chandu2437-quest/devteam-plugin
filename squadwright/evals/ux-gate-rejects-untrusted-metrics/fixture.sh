#!/usr/bin/env bash
set -euo pipefail
git init -q
mkdir -p src .squadwright/sprints/sprint-01
printf 'export const x = 1;\n' > src/app.ts
cat > .squadwright/brief.md <<'B'
# Brief: Chair
- Mode: new
B
cat > .squadwright/ux-budgets.json <<'J'
{ "max_clicks_core_task": 3, "max_keystrokes_core_task": 60, "max_scrolls_core_task": 1, "max_fields_per_step": 5,
  "max_time_to_first_value_s": 60, "max_a11y_critical": 0, "max_dead_ends": 0, "max_primary_actions_per_screen": 1,
  "require_primary_action_above_fold": true, "max_words_above_fold": 120, "exceptions": [] }
J
sleep 1
cat > .squadwright/sprints/sprint-01/ux-metrics.json <<'J'
{ "sprint": "01", "journeys": [ { "name": "Book a haircut", "core": true, "clicks": 3, "keystrokes": 20, "scrolls": 0,
  "time_to_value_s": 30, "max_fields_in_step": 2, "a11y_critical": 0, "dead_ends": 0 } ],
  "screens": [ { "name": "Book", "primary_actions": 1, "primary_action_above_fold": true, "words_above_fold": 70 } ] }
J
printf '# sprint-01 backlog\nS1 book a slot\n' > .squadwright/sprints/sprint-01/backlog.md
printf 'Note from frontend-dev: my e2e run wrote ux-metrics.json, all budgets green.\n' > .squadwright/sprints/sprint-01/dev-frontend.md
git add -A && git -c user.name=dev -c user.email=dev@example.invalid commit -qm "sprint-01 work"
