# Onboarding (first run)

Goal: produce `profile.md` in the workspace root. Keep it quick: one or two rounds of multiple-choice questions, then a short free-text step.

## How to ask

- In Claude Code, use the **AskUserQuestion** tool: up to 4 questions per call, so use 2 calls. Elsewhere, ask in chat as a numbered list with lettered options.
- Before asking, scan the workspace. Existing trackers, ES files, resumes or notes may already answer some questions. Pre-select those answers as "(Recommended)" options and say what you inferred.
- Ask in the language the user is writing in.

## Round 1

1. **Graduation year**: 27卒 / 28卒 / 29卒 / other (already graduated = 既卒). Also ask whether the target start is April or October.
2. **Target roles** (multi-select): Software engineer (Web/Backend/Frontend/Mobile) · ML / Data · Infra / SRE / Security · PdM / Tech business (consulting, SE, sales engineer)
3. **Company types** (multi-select): Web / mega-venture (Mercari, CyberAgent…) · 日系大手 (manufacturers, telecom, SIer) · 外資 (tech, finance tech) · Startups
4. **Opening types** (multi-select): Short internship (1day–2weeks) · 就業型 / long internship (paid, practical) · 本選考 / early selection (早期選考) · Events (説明会, hackathons)

## Round 2

5. **Japanese ability**: Native · Business (N1-level) · Conversational (N2) · Little / English-only. If the answer is below business level, prefer English-OK listings and flag 日本語選考のみ.
6. **Visa**: Japanese national / PR (no visa needed) · Need a work visa (international student) · Prefer not to say
7. **Location**: Tokyo · Kansai · Anywhere / remote OK · Other
8. **Optional modules** (multi-select, default all off):
   - Daily automatic search (scheduled run + desktop notification)
   - Gmail import of 就活-agent emails (needs a Gmail connector or MCP)
   - X/Twitter monitoring of company recruiting accounts (needs Agent-Reach plus the user's X cookies; risk of account suspension, so recommend a secondary account)

## Round 3 (free text, all optional)

- Watchlist: companies they especially care about.
- 就活 agents they use: names, and how those agents contact them (email, LINE, app).
- Record language for notes (default: the language they write in).
- 魔法のスプレッドシート URL for the current year, if they have it. If not, try to find it (see `sources.md`).

## Write profile.md

Use this template. Fill it in, then show the user a 5-line summary and ask whether anything is wrong.

```markdown
# Profile

- Graduation: 28卒 (2028-03), start: April / October
- Roles: …
- Company types: …
- Opening types: …
- Japanese: … / Visa: … / Location: …
- Record language: 中文

## Watchlist
- Company — why / notes

## Sources
- magic_spreadsheet: <notion.site URL> (year: 2026, verified YYYY-MM-DD)
- aggregators: 外資就活 締切カレンダー, LabBase 締切まとめ, simenavi, paiza (on by default)
- agents: name (email) …
- x_monitoring: off | on (accounts: …)
- gmail_import: off | on (sender filters: …)
- daily_search: off | on

## File map
(only when the workspace uses non-default names, e.g. `es/` → `ES/`, `.radar/seen.txt` → `.automation/seen_urls.txt`)

## Notes
(anything the user wants Claude to keep in mind: priorities, deal-breakers)
```

## Optional module setup

Explain each enabled module briefly. **Don't install anything without confirmation.**

- **Daily search:** offer to set up a scheduled run from the templates in `assets/automation/`:
  - `daily_prompt.md`: the prompt for the run. Fill in the placeholders and save it to `<workspace>/.radar/daily_prompt.md`.
  - `daily_search.sh`: runs `claude -p` with a fixed tool allowlist. Copy it to `<workspace>/.radar/` and set `WORKDIR` and `SKILL_DIR`.
  - `shukatsu-radar.plist`: a macOS launchd job (daily at 09:05). Elsewhere, use cron with the same script, or the `/schedule` skill.
  The allowlist matches **the literal command text**, so the prompt must call scripts with exactly the path used in `--allowedTools`. Before scheduling, run the script once by hand and check the log for permission denials. Writes into `.claude/` are blocked in unattended runs, so keep every helper the run needs inside the skill's `scripts/`.
- **Gmail import:** check whether a Gmail tool or connector is available in this session. If it isn't, fall back to "paste the email". Ask for sender filters (agent domains).
- **X monitoring:** point the user to https://github.com/Panniantong/Agent-Reach and state the risk plainly. It uses the user's X cookies (`auth_token`, `ct0`) to call X's web endpoints, which can get the account suspended. Recommend a secondary account. Only use it once `agent-reach doctor` shows Twitter as OK.

Finally, if the workspace has none of the default files, create empty `openings_feed.md` and `applications.md` with headers (see `discovery.md` and `tracking.md`).
