# shukatsu-radar

A [Claude Code](https://claude.com/claude-code) skill for job hunting in Japan's new-grad market (就活 / 新卒 / インターン).

The biggest risk in 就活 is **missing openings you never saw**. shukatsu-radar sweeps the places where openings get posted, filters them by your graduation year and target roles, and keeps a deadline radar. Company research, ES writing and application tracking build on top of that.

## What it does

| Ask | What happens |
|---|---|
| "find internships" · "冬インターン" · "what's open now" | Sweeps 魔法のスプレッドシート, 外資就活, LabBase, Avalon, 理系ナビ and others; filters by 卒 year, role and company type; dedupes; writes a dated section to `openings_feed.md` |
| "any deadlines coming up?" | Deadline radar across the feed and your applications: 🔴 ≤3 days · 🟡 ≤7 · ⚪ ≤30 |
| "research Mercari" | A company note with the new-grad route, conditions, visa, tech, and the company's own values quoted for your ES |
| "write my ES for X" | Picks stories from your story bank, drafts in business Japanese, checks the character limit and consistency with earlier ES |
| "add X" · "X moved to 一次面接" | Updates `applications.md` and the company's timeline |
| Paste an email from a 就活 agent | Extracts the openings (including 非公開ルート), dedupes, adds them to the feed |
| Daily (optional) | An unattended run that reports only new items and sends a desktop notification for deadlines within 3 days |

On first use it asks a few questions (graduation year, roles, company types, Japanese level, visa…) and writes `profile.md`. Every later module reads it.

## Install

**As a plugin** (in Claude Code):

```
/plugin marketplace add ushi02/shukatsu-radar
/plugin install shukatsu-radar@shukatsu-radar
```

**Or copy the skill** into a project or your user skills:

```bash
git clone https://github.com/ushi02/shukatsu-radar
cp -R shukatsu-radar/skills/shukatsu-radar <your-job-folder>/.claude/skills/   # this folder only
# or: ~/.claude/skills/                                                        # every project
```

Then open your job-hunting folder in Claude Code and say "find internships" (or 找实习 / インターン探して).

Requirements: Claude Code with WebSearch/WebFetch, and Python 3.8+ (standard library only) for the Notion fetcher.

## Your workspace

The skill works in whatever folder you run Claude Code from. It creates these as needed and adapts to existing files (record a mapping under `## File map` in `profile.md`):

```
profile.md          who you are + radar settings
openings_feed.md    discovered openings, one dated section per sweep
applications.md     what you decided to pursue
companies/          one note per company
es/                 story bank + per-company ES
.radar/             dedupe keys, run log, daily-run files
```

It works well as an Obsidian vault; links use `[[Name]]` when `.obsidian/` exists.

## Daily automatic search (optional)

Templates are in [`skills/shukatsu-radar/assets/automation/`](skills/shukatsu-radar/assets/automation/): a prompt, a runner script for `claude -p` with a fixed tool allowlist, and a macOS launchd job. Choose "Daily automatic search" during onboarding and Claude will fill them in for you.

Lessons from running it every day:
- `--allowedTools` matches the literal command text. Call scripts with exactly the path the allowlist uses.
- Don't use subagents in unattended runs; they die when the machine sleeps.
- The fetcher's `--seen` flag does the dedupe and prints only new rows, so the run never needs to read the ~500KB JSON.

## The Notion fetcher

`魔法のスプレッドシート` is a public Notion database, which WebFetch sees as an empty page. [`fetch_notion_db.py`](skills/shukatsu-radar/scripts/fetch_notion_db.py) reads it through Notion's public JSON endpoints and works for any public Notion database:

```bash
python3 -I skills/shukatsu-radar/scripts/fetch_notion_db.py "<notion.site URL>" \
  --grad 28 --open --deadline-after 2026-10-19 --compact \
  --seen .radar/seen.txt --seen openings_feed.md --out magic.json
```

It skips untitled rows and columns that aren't in the schema. In 2026, a row in the shared sheet contained one applicant's personal data in hidden columns.

Tests: `python3 -m unittest discover tests`

## Principles

- **Never fabricate.** Unverifiable facts are marked `未確認`, and aggregator deadlines are checked against official pages when the deadline is close.
- **Public sources only by default.** X monitoring (via your own cookies) and Gmail import are opt-in, and their risks are stated up front.
- **Your data stays in your folder.** `.gitignore` excludes the workspace files in case you keep your job folder next to this repo.

Not affiliated with any of the sites above. Recruiting details change every year; always confirm on the company's official page before you apply.


## License

MIT
