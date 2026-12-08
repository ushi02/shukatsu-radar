---
name: shukatsu-radar
description: Finds open internships and 本選考 openings for students and new grads job hunting in Japan (就活, 新卒, インターン). Sweeps public sources such as 魔法のスプレッドシート, 外資就活, LabBase and Avalon, filters by the user's graduation year and target roles, checks that every link is alive, and keeps a deadline radar. Use when the user asks things like "find internships", "what's open now", "冬インターン", "本選考", "早期選考", "any deadlines coming up", "check my watchlist", or "daily search", or pastes an email from a job-hunting agent (就活エージェント). Chinese triggers: 找实习, 找岗位, 有什么在招, 截止日期. Not for company research, ES writing or application tracking.
---

# shukatsu-radar

A radar for openings in the Japanese new-grad market (就活). The biggest risk in 就活 is **missing openings you never saw**. This skill does one thing: find openings that fit the user, keep the list clean (no dead links, no expired rows), and flag deadlines. Company research, ES writing and application tracking are out of scope.

## Step 0 — always: load the profile

Look for `profile.md` in the workspace root (the user's job-hunting folder, usually the cwd).

- **Missing** → run onboarding first: read `references/onboarding.md` and follow it. Don't sweep until the profile exists, though you can finish a quick one-off question first if the user is in a hurry.
- **Present** → read it. Use its settings everywhere: graduation year, roles, company types, language, visa, record language, enabled sources, and the file map.

## What to read

| User intent | Read |
|---|---|
| Find openings: interns / 本選考 / "what's open" / seasonal (冬インターン, 早期選考) / a specific company's openings / the daily run | `references/discovery.md` + `references/sources.md` |
| Pasted email from a 就活 agent, or "import this" | `references/discovery.md` (section: Agent email import) |
| Deadlines: "what's due soon" / deadline radar | `references/discovery.md` (section: Deadline radar) |
| Change the profile ("I also want PdM roles", "turn on X monitoring") | Edit `profile.md` directly, then confirm the change |

## Workspace layout (defaults)

```
<workspace>/
├── profile.md            who the user is + radar settings + file map
├── openings_feed.md      open openings, インターン and 本選考 parts, sorted by deadline
└── .radar/              seen.txt (dedupe keys) · run_log.txt · daily-run files (assets/automation/)
```

If the workspace already uses different names (for example `.automation/` instead of `.radar/`), **don't rename the user's files.** Record the mapping under `## File map` in `profile.md` and use the existing files from then on.

## Ground rules

1. **Never fabricate.** That covers openings, deadlines, URLs and conditions. If a fact can't be verified, write `未確認`/`unverified` and say where it came from. An aggregator can be stale, so link the official page when you can.
2. **Filter hard on graduation year.** 28卒 = graduates in March 2028 (and Sept 2027–2028 for most "Class of 2028" programs). Drop anything explicitly for another year. Keep 全学年 entries and entries with no year limit.
3. **New grad / intern only by default.** Skip 中途 / 経験者 roles unless the profile says otherwise. When in doubt, skip rather than mislabel.
4. **Records go in the user's record language** (profile). Keep company names, program names and Japanese terms in their original form; don't translate or romanize them.
5. **Deadlines first.** When you present openings, sort by deadline and flag anything due within 7 days.
6. **Protect personal data.** Shared sources sometimes leak other people's data (names, emails, résumés). Never copy it into the workspace or chat; tell the user where you saw it.
7. **Respect platforms.** Read public pages and public APIs only. Optional sources that use the user's own login cookies (X via Agent-Reach) or mailbox (Gmail) are opt-in, and their risks must be stated (see `references/sources.md`).
8. **Learn and persist.** When a source breaks, moves (for example 魔法のスプレッドシート gets a new URL every year), or proves especially useful, update the user's `profile.md` source settings and tell the user. If the lesson is general, also update `references/sources.md`.
9. If the workspace is an Obsidian vault (it has `.obsidian/`), link internally with `[[Name]]`, not `[text](path)`.
