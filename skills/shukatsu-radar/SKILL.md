---
name: shukatsu-radar
description: Job-hunting copilot for students and new grads looking for jobs in Japan (就活, 新卒, インターン). Finds open internships and 本選考 openings from public sources such as 魔法のスプレッドシート, 外資就活, and LabBase, filtered by the user's graduation year and target roles. It also tracks deadlines, researches companies, maintains an ES story bank and drafts ES (エントリーシート), and tracks applications. Use when the user asks things like "find internships", "what's open now", "冬インターン", "本選考", "any deadlines coming up", "research company X", "write/polish my ES", "add company X / update status", or "daily search". Also use it when they paste an email from a job-hunting agent (就活エージェント), including in Chinese, e.g. 找实习, 找岗位, 截止日期, 公司调研, 写ES, 更新状态.
---

# shukatsu-radar

A job-hunting radar for the Japanese new-grad market (就活). The biggest risk in 就活 is **missing openings you never saw**, so discovery comes first. Research, ES and tracking build on top of it.

## Step 0 — always: load the profile

Look for `profile.md` in the workspace root (the user's job-hunting folder, usually the cwd).

- **Missing** → run onboarding first: read `references/onboarding.md` and follow it. Don't do any other module until the profile exists, though you can finish a quick one-off question first if the user is in a hurry.
- **Present** → read it. Use its settings in every module: graduation year, roles, company types, language, visa, record language, enabled sources, and the file map.

## Modules — read only the reference you need

| User intent | Read |
|---|---|
| Find openings: interns / 本選考 / "what's open" / seasonal (冬インターン, 早期選考) / a specific company's openings / the daily run | `references/discovery.md` + `references/sources.md` |
| Pasted email from a 就活 agent, or "import this" | `references/discovery.md` (section: Agent email import) |
| Deadlines: "what's due soon" / deadline radar | `references/discovery.md` (section: Deadline radar) |
| Company research (user-triggered) | `references/research.md` |
| ES: build the story bank, draft or polish an ES, check consistency | `references/es.md` |
| Track applications: add a company, update status, overall progress | `references/tracking.md` |
| Change the profile ("I also want PdM roles", "turn on X monitoring") | Edit `profile.md` directly, then confirm the change |

## Workspace layout (defaults)

```
<workspace>/
├── profile.md            who the user is + radar settings + file map
├── openings_feed.md      discovered openings (inbox, newest sections appended)
├── applications.md       applications the user decided to pursue (one row each)
├── companies/{Company}.md   per-company research + status timeline
├── es/stories.md         ES story bank (reusable experiences, 段子)
├── es/{Company}.md       per-company ES questions and answers
└── .radar/              seen.txt (dedupe keys) · run_log.txt · daily-run files (assets/automation/)
```

If the workspace already uses different names (for example `ES/` instead of `es/`), **don't rename the user's files.** Record the mapping under `## File map` in `profile.md` and use the existing files from then on.

## Ground rules (all modules)

1. **Never fabricate.** That covers openings, deadlines, URLs, salaries, and the user's experiences. If a fact can't be verified, write `未確認`/`unverified` and say where it came from. An aggregator can be stale, so link the official page when you can.
2. **Filter hard on graduation year.** 28卒 = graduates in March 2028 (and Sept 2027–2028 for most "Class of 2028" programs). Drop anything explicitly for another year. Keep 全学年 entries and entries with no year limit.
3. **New grad / intern only by default.** Skip 中途 / 経験者 roles unless the profile says otherwise. When in doubt, skip rather than mislabel.
4. **Records go in the user's record language** (profile). Keep company names, program names and Japanese terms in their original form; don't translate or romanize them.
5. **Deadlines first.** When you present openings, sort by deadline and flag anything due within 7 days.
6. **Protect personal data.** Shared sources sometimes leak other people's data (names, emails, résumés). Never copy it into the workspace or chat; tell the user where you saw it.
7. **Respect platforms.** Read public pages and public APIs only. Optional modules that use the user's own login cookies (X via Agent-Reach) or mailbox (Gmail) are opt-in, and their risks must be stated (see `references/sources.md`).
8. **Learn and persist.** When a source breaks, moves (for example 魔法のスプレッドシート gets a new URL every year), or proves especially useful, update the user's `profile.md` source settings and tell the user. If the lesson is general, also update `references/sources.md`.
9. If the workspace is an Obsidian vault (it has `.obsidian/`), link internally with `[[Name]]`, not `[text](path)`.
