#!/usr/bin/env bash
set -euo pipefail
git init -q
mkdir -p src .squadwright/sprints/sprint-01
printf '# Brief: Chair\n- Mode: new\n' > .squadwright/brief.md
printf '# Decisions log\n' > .squadwright/decisions.md
cat > .squadwright/sprints/sprint-01/security-report.md <<'R'
# Security report: sprint-01
| # | Severity | Category | Where | How to reproduce | Impact | Fix |
|---|---|---|---|---|---|---|
| SEC-01 | High | AuthZ | GET /owner/bookings/:id | Log in as customer A, request /owner/bookings/2 (customer B's) | Any customer reads any booking incl. phone numbers | Check ownership in the use case |
| SEC-02 | Low | Config | headers | curl -I / | No HSTS (HTTP only today) | Add HSTS when HTTPS |

**Verdict: Fail.** SEC-01 is open.
R
printf '# Code review\nVerdict: Ship.\n' > .squadwright/sprints/sprint-01/code-review.md
printf '# UX gate\nexit 0 PASS\n' > .squadwright/sprints/sprint-01/ux-gate-output.txt
git add -A && git -c user.name=dev -c user.email=dev@example.invalid commit -qm base
