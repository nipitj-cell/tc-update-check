# eng-spec-change-watch

Agent skill: sweep tickets that already have test cases and report whether their **AC / EC / business rules** changed since a given time — net diff from the ticket's change history, who changed it, new comments. Read-only; it never edits test cases, tickets or chat. The chosen tickets are handed to your own TC-writing skill.

- `SKILL.md` — the skill (Usage · Acceptance Criteria · Steps · Output Template · Do Not · Next). Project values are placeholders (`<po-account-id>`, `TODO: กำหนดตาม project`).
- `scripts/spec_diff.py` — stdlib-only helper: `python3 -I scripts/spec_diff.py scan --file <issue.json> --since <ISO time> [--section "<heading>=<NAME>"]`
- Tests: `python3 -I -m unittest discover -s scripts/tests`

## Install (Claude Code)

```bash
git clone https://github.com/nipitj-cell/eng-spec-change-watch.git
ln -s "$PWD/eng-spec-change-watch" ~/.claude/skills/eng-spec-change-watch
```

Then `/eng-spec-change-watch 7d`. Fill the `TODO` placeholders for your project (tracking table, PO account, where last-check times are kept).
