# Changelog

## 1.1.0 (2026-12-11)

**Renamed from DevTeam to Squadwright.**

- Plugin `squadwright`, marketplace `squadwright-marketplace`, plugin folder `squadwright/`.
- Commands are now `/squadwright:kickoff` and `/squadwright:sprint`; agents are `squadwright:<role>`.
- The shared workspace in your project is now `.squadwright/` (was `.devteam/`). Rename the folder in an
  existing project to keep its history.
- If you installed `devteam@devteam-marketplace`, uninstall it and install `squadwright@squadwright-marketplace`.

## 1.0.1 (2026-12-11)

Preparing for the Anthropic plugin directory.

- Pin the Playwright MCP server to `@playwright/mcp@0.0.87` (the directory refuses `@latest`).
- Add `devteam/README.md`: the listing description, including what the plugin runs, sends and fetches.
- Install troubleshooting note in both READMEs: adding the marketplace is not enough; install the plugin too.

## 1.0.0 (2026-12-11)

First public release.

- **Team:** a Senior Architect (the `sprint` skill) and 12 specialist agents: product strategist, product
  manager, system designer, UI/UX designer, frontend and backend developers, code reviewer, security
  engineer, UX test engineer, attention analyst, budget controller and staffing manager.
- **New and existing projects:** kickoff detects which one it is; existing projects get an Onboard sprint
  that audits code, security, UX, costs and licenses without changing anything.
- **Decision cards:** every key choice comes with a recommended option; your answers are logged.
- **Gates that block a sprint:** code review, security (no open Critical or High), the UX gate (trusts only
  the UX tester's measurements taken after the last code change) and the check guard (deleted or skipped
  tests, removed assertions, disabled rules).
- **Engineering standards:** modular monolith, feature-first folders, global vs individual concerns,
  SOLID without over-engineering, integrations behind ports with fakes.
- **Budget control:** costs now and at 10×, a ledger against your cap, open-source license audit.
- **Hiring loop:** the staffing manager recommends one-off or permanent hires with role briefs.
- **Tests:** 22 script unit tests and 6 behaviour evals (1.00 with the plugin, 0–0.83 without).

Developed through three full end-to-end test runs (new product, existing project, re-run); about 60 issues
found and fixed along the way.
