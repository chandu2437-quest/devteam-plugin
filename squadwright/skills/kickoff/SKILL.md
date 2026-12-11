---
name: kickoff
description: Start Squadwright on a project, new or already partly built. Detects whether the folder already has code, confirms it with the developer, interviews them briefly, creates the .squadwright/ workspace every agent shares, and hands over to the sprint playbook. Use when the user says "kickoff", "new product", "start a project with squadwright", "use squadwright on my existing project", or when the sprint skill finds no .squadwright/ folder.
---

# Kickoff

## 1. Detect the starting point
Look at the project root before asking anything:
- Source files outside `node_modules`, `vendor`, `.git` and build output (count them by extension).
- Manifests: `package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `Gemfile`, `composer.json`, `*.csproj`, `pubspec.yaml`.
- Git history: number of commits, first and last commit dates.
- README, docs, existing tests, CI config, `.env.example`, design files.

A git repository with zero commits and no source files counts as new.

Summarise what you found in 2–3 lines (e.g. "Next.js + Prisma app, 214 source files, 380 commits since March, tests in `__tests__`, no CI").

## 2. Ask the mode
Ask with AskUserQuestion. Put the option that matches what you detected first, labelled "(Recommended)":
- **New product from scratch:** the folder is empty or has only boilerplate.
- **Existing, partly built project:** there is real code; the team onboards to it, documents it as it is, measures a baseline, and continues from there.

If the folder has real code but the developer picks "from scratch", confirm once that the team should ignore the existing code (nothing will be deleted), and note it in `decisions.md`.

## 3. Interview (short)
Ask at most 4 questions with AskUserQuestion, each with a recommended default.

**New product:**
- What is the product and who is it for? (free text)
- What is the main job the user should get done in their first minute?
- Constraints: monthly budget cap for paid services and licenses (default: free tiers only until approved), how it must run now (e.g. localhost with one command) and how it will be distributed later (SaaS, self-hosted, app store, open source, undecided: this decides license risk and when hosting must be chosen), deadline, team skills, and scope limits (max stories for the MVP and per sprint).
- How strict should the UX budgets be? (Default: core task ≤ 3 clicks, first value < 60 s.)

**Existing project:**
- What is the product, who uses it today, and what state is it in? (e.g. "MVP half done", "live with users but slow and confusing")
- What is the goal now? Options: finish the MVP / improve UX and conversion / stabilise and fix quality / scale and performance / add a new feature area.
- What must not change? (stack, APIs other clients use, database, brand, deadlines, parts another team owns)
- Budget cap and distribution model (as above). UX budgets start at the defaults; the baseline will show how far off the product is.

## 4. Create the workspace
In the project root, copy from `${CLAUDE_PLUGIN_ROOT}/templates/`:

```
.squadwright/
  brief.md              ← from templates/brief.md: mode, detection summary, interview answers, scope limits
  decisions.md          ← empty log, from templates/decisions.md
  ux-budgets.json       ← from templates/ux-budgets.json, adjusted to the interview answer
  product/              ← PRD, competitors, roadmap
  architecture/adr/     ← structure and standards in architecture/, decision records in adr/ (existing: as-is documentation)
  design/               ← direction, tokens, mockups (existing: extracted tokens)
  baseline/             ← existing projects only: health and UX measured before anything changes
  sprints/              ← sprint-NN folders
  budget/ledger.md      ← from templates/ledger.md, with the cap filled in
  team/roster.md        ← who has been hired and why, from templates/roster.md
```

Skip anything that already exists. Add `.squadwright/tmp/` to `.gitignore` (create `.gitignore` if it does not exist). Do not change any other existing file.
If the folder is not a git repository, recommend `git init` at a decision gate; reviews compare against commits.

## 5. Hand over
Confirm the brief back to the developer in 5 lines, then run the `sprint` skill. It starts with Sprint 0 (new) or the Onboard sprint (existing).
