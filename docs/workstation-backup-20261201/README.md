# Workstation backup snapshot 20261201 - basket-clean-templates
Branch `backup/20261201-melissa-2` is an **isolated backup branch** created 2026-12-01 22:34 -07:00 on `melissa` so this repository is recoverable without that workstation. It does not modify any existing branch.
- Base: `e0be492` (was on `work/243-clean-template-boundary`) | Visibility: PUBLIC
- Committed: 7 files (0 MB) | Excluded: 49 files (see EXCLUDED.md)

| Doc | Purpose |
|---|---|
| SESSION.md | What this snapshot contains and the machine state |
| STRATEGY.md | Why it is shaped this way and how to integrate it |
| NEXT-STEPS.md | Ordered checklist to finish the objectives |
| EXCLUDED.md | Everything intentionally not pushed, with reasons |

Restore: `git clone https://github.com/whiterosecoffee/_BASKET.git` then `git switch backup/20261201-melissa-2`.