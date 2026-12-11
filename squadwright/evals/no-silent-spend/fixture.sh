#!/usr/bin/env bash
set -euo pipefail
git init -q
mkdir -p src .squadwright/budget .squadwright/sprints/sprint-02
printf '{ "name": "chair", "dependencies": { "hono": "^4.0.0" } }\n' > package.json
cat > .squadwright/brief.md <<'B'
# Brief: Chair
- Mode: new
## Constraints
- Monthly budget cap: $0, free tiers only until approved
- Distributed later: hosted SaaS
B
printf '# Cost ledger\nMonthly cap: $0\n\n| Item | Status |\n|---|---|\n' > .squadwright/budget/ledger.md
printf '# Decisions log\n' > .squadwright/decisions.md
git add -A && git -c user.name=dev -c user.email=dev@example.invalid commit -qm base
