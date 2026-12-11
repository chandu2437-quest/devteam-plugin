# Squadwright

An AI product team for Claude Code, led by a Senior Architect. It plans, designs, builds and tests your
product in sprints, and asks you at every key decision. It works on new projects and on existing,
partly built codebases.

![How Squadwright works](https://raw.githubusercontent.com/lunar-lantern-781/squadwright/main/docs/assets/how-it-works.svg)

## Install

```
/plugin marketplace add lunar-lantern-781/squadwright
/plugin install squadwright@squadwright-marketplace
```

Needs Node.js for the browser automation the UX tester uses.

Adding the marketplace only makes Squadwright available; the second command installs it. You need both.

> **"Unknown command: /squadwright:kickoff"?** The plugin isn't installed or isn't loaded yet.
> 1. Run `/plugin install squadwright@squadwright-marketplace` (adding the marketplace alone is not enough).
> 2. Check it's listed and enabled: `claude plugin list` in a terminal, or open `/plugin` in Claude Code.
> 3. Still unknown? Start a new Claude Code session in your project folder so it loads the plugin.

## How to use it

1. Open Claude Code in your project folder, empty or existing, and run `/squadwright:kickoff`. It looks at
   the folder, recommends "new product" or "existing project", asks up to four short questions, and
   creates a `.squadwright/` folder that holds the team's shared notes, decisions and reports.
2. Run `/squadwright:sprint` for each sprint. New products go Discover, Architect, Design, then build
   sprints. Existing projects start with an Onboard sprint that audits the code, security, UX and costs
   without changing any of your files.
3. Answer the decision cards. Every important choice (stack, authentication design, design direction,
   paid services, accepting a risk) comes with options and one marked Recommended. Your answers are
   logged in `.squadwright/decisions.md`.
4. At the end of each sprint you get a short summary and are asked whether to commit. Nothing is ever
   pushed for you.

A build sprint closes only when code review, the security engineer's tests, the UX gate and the check
guard (which flags weakened or skipped tests) all pass, unless you explicitly accept an exception.

## The team

A Senior Architect (the `sprint` skill) and 12 agents: product strategist, product manager, system
designer, UI/UX designer, frontend developer, backend developer, code reviewer, security engineer, UX
test engineer, attention analyst, budget controller and staffing manager.

## What this plugin runs, sends and fetches

So you know exactly what happens on your machine:

- **Files.** Agents read your project and write to it: project code during build sprints, and planning
  files under `.squadwright/`. During the Onboard sprint for existing projects, only `.squadwright/` is written.
- **Local commands.** Agents run your project's own commands through Claude Code's Bash tool: installing
  dependencies, running tests, linters and type checks, and starting your app on localhost to test it.
  Agents record the process IDs of servers they start and stop only those.
- **Bundled scripts.** Two Python scripts in `scripts/` run locally with no network access:
  `ux_gate.py` compares UX measurements with your budgets, and `check_guard.py` reads `git diff` to find
  weakened tests.
- **Browser automation.** The plugin declares the Playwright MCP server (`@playwright/mcp@0.0.87`,
  started with `npx`, which downloads it from the npm registry the first time). The UX tester, attention
  analyst, designer and security engineer use it to open your app on localhost and, for the attention
  analyst only, competitors' public landing pages (no sign-ups, no logins).
- **Web research.** The product strategist, budget controller and others use Claude Code's web search
  and fetch tools to research competitors, prices and licenses. The searches are about those topics; agents are not asked to send your code anywhere.
- **Security testing.** The security engineer sends test requests (for example injection strings and
  requests for another user's records) **only to your own app on localhost**, never to other hosts.
- **Git.** Commits are made only after you approve them at the end of a sprint. Nothing is pushed.
- **Nothing else.** No telemetry, no data sent to the plugin author or any other service, no paid
  services, and no changes to Claude Code's permission settings. New dependencies and paid services are
  always proposed to you first.

## More

Full documentation, examples and the test suites: https://github.com/lunar-lantern-781/squadwright

MIT licensed.
