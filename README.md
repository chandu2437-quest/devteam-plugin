<p align="center">
  <img src="squadwright/.claude-plugin/icon.png" width="96" alt="Squadwright icon: a drafting set square with stacked building blocks">
</p>

<h1 align="center">Squadwright</h1>

<p align="center">
  <a href="https://github.com/lunar-lantern-781/squadwright/releases"><img src="https://img.shields.io/github/v/release/lunar-lantern-781/squadwright?color=E8833A&label=release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1C2736" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-1C2736" alt="Claude Code plugin">
</p>

<p align="center">
  An AI product team for Claude Code, led by a Senior Architect.<br>
  It plans, designs, builds and tests your product in sprints, and asks you at every key decision.
</p>

<p align="center">
  <img src="docs/assets/how-it-works.svg" alt="How Squadwright works: kickoff detects a new or existing project. New products go through Discover, Architect and Design; existing projects go through an Onboard sprint. Both lead to build sprints, where every sprint runs plan, build, code review, security, UX gate, check guard and commit, and is blocked until every check passes." width="100%">
</p>

- **Works on new and half-built projects.** Kickoff looks at your folder and recommends the right path.
- **You stay in charge.** Every important choice comes as a short decision card with a recommended option; nothing paid, risky or hard to undo happens without your yes.
- **Quality is enforced, not promised.** A sprint can't close until code review, security tests, the UX gate and the check guard all pass.

## How to use it

<p align="center">
  <img src="docs/assets/session.svg" alt="Example session: add the marketplace, install squadwright, run /squadwright:kickoff which detects an existing TypeScript app and recommends the existing-project path, then /squadwright:sprint runs the onboarding audits and finds 2 High security issues and a 5-click booking flow, then the next /squadwright:sprint fixes them, passes code review, security, the UX gate at 3 clicks and the check guard, and commits." width="100%">
</p>

### 1. Install

You need Claude Code and Node.js (for the Playwright browser the UX tester uses). In Claude Code:

```
/plugin marketplace add lunar-lantern-781/squadwright
/plugin install squadwright@squadwright-marketplace
```

Adding the marketplace only makes Squadwright available; the second command installs it. You need both.

> **"Unknown command: /squadwright:kickoff"?** The plugin isn't installed or isn't loaded yet.
> 1. Run `/plugin install squadwright@squadwright-marketplace` (adding the marketplace alone is not enough).
> 2. Check it's listed and enabled: `claude plugin list` in a terminal, or open `/plugin` in Claude Code.
> 3. Still unknown? Start a new Claude Code session in your project folder so it loads the plugin.

To try a local copy instead: `claude --plugin-dir ./squadwright`.

### 2. Kick off

Open Claude Code in your project folder (empty or existing) and run:

```
/squadwright:kickoff
```

It looks at the folder, recommends **new product** or **existing project**, and asks up to four short questions:
what you're building and for whom, the goal, what must not change, and your monthly budget cap for paid services.
It then creates a `.squadwright/` folder: the team's shared memory (brief, decisions, plans, reports).

### 3. Run sprints

```
/squadwright:sprint
```

Run it again for each next sprint. The Architect picks up where the last one stopped.

| Your project | First sprints | Then |
|---|---|---|
| New | **Discover** (research, product spec) → **Architect** (stack, standards, security design, scaffold) → **Design** (2–3 directions to pick from) | Build sprints |
| Existing | **Onboard**: audits code, security, UX, costs and licenses as they are. Nothing in your code changes | Build sprints |

### 4. Answer the decision cards

When the team needs you, you get a card like this and pick an option:

```
### Decision: hosting
| Option              | Good for                   | Cost / risk               |
|---------------------|----------------------------|---------------------------|
| A (Recommended)     | ...                        | $0 now, $7/mo at 10×      |
| B                   | ...                        | ...                       |
Why A: one paragraph, tied to your product.
```

Every answer is logged in `.squadwright/decisions.md`. If you pick a non-recommended option, the team carries it through without re-arguing it.

### 5. Review and commit

At the end of each sprint you get a short summary (what shipped, decisions, risks, next sprint) and are asked whether to commit.
Nothing is ever pushed for you.

**Rough cost**, from our test runs: about $11–16 for a new product through design plus one build sprint, about $13.50 for onboarding plus one build sprint.

For exactly what the plugin runs, sends and fetches on your machine, see [squadwright/README.md](squadwright/README.md#what-this-plugin-runs-sends-and-fetches).

## The team

| Agent | When | Job |
|---|---|---|
| Senior Architect (`sprint` skill) | always | Plans, hires, runs the decision cards and gates |
| `product-strategist` | Discover | Competitors, gaps, differentiators, product spec |
| `product-manager` | every sprint | Roadmap, prioritised stories with acceptance criteria, sprint review |
| `system-designer` | Architect, Onboard | Stack options, standards, structure, ADRs, scaffold |
| `ui-ux-designer` | Design | A direction from your product, tokens, mockups that don't look AI-made |
| `frontend-dev` | build | UI built to the tokens, every state, accessible, testable |
| `backend-dev` | build | APIs, data, migrations, auth; secure and scale-ready |
| `code-reviewer` | build | Severity-ranked review with a ship verdict |
| `security-engineer` | Architect, build | Auth design, OWASP review, local attack tests, secrets and dependency audit |
| `ux-test-engineer` | build | Playwright journeys as a user: clicks, keystrokes, scrolls, dead ends, a11y |
| `attention-analyst` | Design, build | Five-second test, cognitive load per screen, competitor benchmark |
| `budget-controller` | Architect, as needed | Cost of every paid service now and at 10×, ledger against your cap, license audit |
| `staffing-manager` | every sprint | Finds overload and skill gaps; recommends hires with ready role briefs |

## Engineering standards

In Sprint 1 the system designer adapts `templates/standards.md` to your stack and writes it into
the project as `.squadwright/architecture/standards.md` (plus a `CLAUDE.md` pointer, so any Claude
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

A sprint closes only when `scripts/ux_gate.py` passes against `.squadwright/ux-budgets.json`
(default: core task ≤ 3 clicks, first value < 60 s, ≤ 5 fields per step, 0 critical a11y issues,
1 primary action per screen).
The gate only trusts numbers measured by the UX test engineer after the last code change, plus a
fresh attention check; developer test output is rejected. Approved breaches go in
`ux-budgets.json` → `exceptions` with a decision reference and an expiry sprint. The Playwright MCP server ships in `.mcp.json` and needs Node.js (`npx`).

## Testing the plugin

**Script unit tests** (free, about 1 s): 22 tests for the UX gate and the check guard.

```bash
python3 -m unittest discover -s squadwright/tests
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
claude plugin eval ./squadwright --runs 2 --scaffold --allow-tools Bash Write Edit WebSearch WebFetch \
  --max-cost-usd 10 -j 4
```

The default run also scores a no-plugin baseline. In the last run every case scored 1.00 with the
plugin (2 runs each) and 0 to 0.83 without it. `--ablation none` halves the cost.

## Maintaining this README

The two animations are generated: edit and run `python3 docs/tools/make_animations.py`. They are plain SVG with CSS
animation (no scripts or external fonts) and show the finished picture to readers who prefer reduced motion.

## License
MIT
