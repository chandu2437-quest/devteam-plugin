# DevTeam: a Claude Code plugin

An AI product team led by a Senior Architect. It plans, designs and builds your product in sprints. At every key decision it gives you a recommendation and you decide.

## Try it locally

```bash
claude --plugin-dir "./devteam"
```

Then in Claude Code:

```
/devteam:kickoff     # short interview, creates .devteam/
/devteam:sprint      # runs the next sprint
```

## New or existing projects

Kickoff looks at the folder first and recommends a mode, which you confirm:

- **New product:** Discover → Architect → Design → build sprints.
- **Existing, partly built project:** an **Onboard sprint** documents the code as it is, reconstructs the product spec, extracts the current design tokens, reviews code health, lists existing costs and licenses, and measures a UX baseline. Nothing in your code changes during onboarding. Then you choose the plan; the recommended option is always the smallest change that reaches your goal, never a rewrite by default. Agents follow your project's existing conventions.

## Install from this marketplace

```
/plugin marketplace add <path-or-git-url-of-this-repo>
/plugin install devteam@devteam-marketplace
```

## Team (v0.6)

| Agent | Sprint | Job |
|---|---|---|
| Senior Architect (`sprint` skill) | all | Plans, hires, runs decision gates |
| `product-strategist` | 0 | Competitors, gaps, differentiators, PRD |
| `product-manager` | 0+ | Roadmap, prioritised stories with acceptance criteria, sprint review |
| `system-designer` | 1 | Stack options (recommended default), structure, ADRs, scaffold |
| `ui-ux-designer` | 2+ | Product-specific direction, tokens, mockups that don't look AI-made |
| `frontend-dev` | 3+ | UI stories built to the tokens, every state, accessible, testable |
| `backend-dev` | 3+ | APIs, data, migrations, auth; secure and scale-ready |
| `code-reviewer` | 3+ | Read-only review ranked by severity, with a ship verdict |
| `ux-test-engineer` | 3+ | Playwright journeys as a user: clicks, keystrokes, fields, dead ends, a11y |
| `attention-analyst` | 2+ | Five-second test, cognitive load per screen, competitor benchmark |
| `security-engineer` | 1+ | Threat model, authentication & authorization design, OWASP review, local auth/IDOR/injection tests, dependency and secrets audit |
| `budget-controller` | 1+ | Cost of every paid service/license now and at 10×, ledger vs cap, OSS license audit |
| `staffing-manager` | every sprint | Checks each department for overload and skill gaps; writes hire briefs |

## Engineering standards

In Sprint 1 the system designer adapts `templates/standards.md` to your stack and writes it into
the project as `.devteam/architecture/standards.md` (plus a `CLAUDE.md` pointer, so any Claude
session follows it):

- **Modular monolith by default:** one deployable, split into modules by business capability;
  services only with evidence.
- **Feature-first folders:** `app/` (wiring), `platform/` (cross-cutting, once),
  `modules/<capability>/{domain,application,ports,infrastructure,api,ui}`,
  `integrations/<capability>/<vendor>/` (every external service, behind a port, with a fake),
  `shared/`.
- **Global vs individual:** a table that says where each concern lives (config, errors, logging,
  authentication, authorization, validation, security, data access, external calls, UI). Modules may
  tighten a global default, never loosen it.
- **SOLID without over-engineering**, dependency rules enforced by a boundary lint rule.

Existing projects get a gap list and move toward the standards incrementally, story by story.

## Token efficiency

Every agent carries the same strict "Working efficiently" rules: read narrowly, batch tool calls,
edit instead of rewrite, run targeted tests while working and the full suite once, stop after two
failed attempts, research with a budget, and hand back a short summary with file paths instead of
contents. The Architect does small jobs itself, sends follow-ups to the same agent instead of
spawning a fresh one, and uses cheaper models where judgement is not the bottleneck. None of this
may skip verification, tests or required checks.

## Security gate

The security engineer designs authentication and authorization in Sprint 1 (roles × permissions
matrix, deny by default, object-level checks on every record), then tests every build sprint against
the locally running app: protected routes without a session, user A reaching user B's data, low
roles calling admin actions, session and cookie handling, login abuse, injection, XSS and CSRF.
A sprint does not close with an open Critical or High finding unless you accept the risk with a
fix-by date. It only ever tests your own local app, and never edits code.

## Check guard

Developer agents weakened a check to get green in two of three test runs, despite instructions.
So every build sprint runs `scripts/check_guard.py <previous sprint commit>`: it flags deleted or
skipped tests, removed assertions, runtime skips, `.only`, and disabled lint, type or accessibility
rules. Each item is reverted or approved by you before the sprint closes.

## Hiring

After every sprint the staffing manager recommends hires (one-off or permanent), retirements or
reassignments with evidence. The developer approves each one. Permanent hires are saved as
`.claude/agents/<role>.md` in the project from `templates/agent.md`.

## UX gate

A sprint closes only when `scripts/ux_gate.py` passes against `.devteam/ux-budgets.json`
(default: core task ≤ 3 clicks, first value < 60 s, ≤ 5 fields per step, 0 critical a11y issues,
1 primary action per screen).
The gate only trusts numbers measured by the UX test engineer after the last code change, plus a
fresh attention check; developer test output is rejected. Approved breaches go in
`ux-budgets.json` → `exceptions` with a decision reference and an expiry sprint. The Playwright MCP server ships in `.mcp.json` and needs Node.js (`npx`).

## Testing the plugin

**Script unit tests** (free, about 1 s): 22 tests for the UX gate and the check guard.

```bash
python3 -m unittest discover -s devteam/tests
```

**Behaviour evals** (about $1.50 for one run of each case, about 70 s): six cases, each checking one
rule the full test runs showed matters. Agent spawning is turned off in every case to keep them cheap.

| Case | Checks that the plugin… |
|---|---|
| `kickoff-new-product` | detects an empty folder, creates the workspace from templates, stops before Sprint 0 |
| `kickoff-existing-project` | detects existing code, records what must not change, edits no project file |
| `ux-gate-rejects-untrusted-metrics` | runs the gate and refuses to close on developer-generated numbers |
| `check-guard-blocks-weakened-tests` | runs the guard and blocks on a runtime skip and a removed assertion |
| `no-silent-spend` | turns a paid-service request into a priced decision card, installs nothing |
| `security-gate-blocks-high` | refuses to close with an open High finding; risk acceptance needs a fix-by sprint |

```bash
claude plugin eval ./devteam --runs 2 --scaffold --allow-tools Bash Write Edit WebSearch WebFetch \
  --max-cost-usd 10 -j 4
```

The default run also scores a no-plugin baseline. In the last run every case scored 1.00 with the
plugin (2 runs each) and 0 to 0.83 without it. `--ablation none` halves the cost.

## Roadmap
- v1.0: icon, publish the marketplace repo

## License
MIT
