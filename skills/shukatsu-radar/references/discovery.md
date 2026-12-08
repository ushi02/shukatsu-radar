# Discovery: find openings

Read `sources.md` alongside this file for how to access each source.

## Modes

| Mode | Trigger | Scope |
|---|---|---|
| **Sweep** | "find internships", "what's open", "冬インターン", "anything I'm missing" | All Tier 1 sources, filtered by the profile. Optionally narrowed by season or type |
| **Watch** | "check Mercari / my watchlist" | The watchlist companies' official pages + their rows in Tier 1 sources |
| **Daily** | Scheduled non-interactive run | Sweep restricted to items **new since last run** + Watch + deadline radar |
| **Agent email import** | User pastes / forwards a 就活-agent email | Parse → dedupe → feed |

## Sweep procedure

1. **Magic spreadsheet:** run `fetch_notion_db.py` with `--grad <N> --open --deadline-after <today> --compact --seen <seen file> --seen openings_feed.md --out <scratch>/magic.json` (see `sources.md`). It prints only the rows not seen before, one per line; read the JSON only for the details of rows you keep. Write it to the scratchpad, not the workspace.
2. **Aggregators:** find the current deadline-calendar articles on 外資就活 and LabBase (search with this month and the user's 卒 year), then WebFetch them. Narrow to the user's roles and company types.
3. **Broad keyword search.** Run 3–5 WebSearches in parallel, such as `エンジニア インターン <N>卒 募集中`, `エンジニア インターン <season> <N>卒 締切 <month>`, `就業型インターン ソフトウェアエンジニア <N>卒`, and an English one if the user's Japanese is below business level. Expect mostly roundup pages. Their value is in **surfacing new aggregators** (deadline calendars you haven't used yet). Fetch any new calendar you find, and if it's good, add it to `sources.md`. Search snippets alone are too stale to cite.
   **If the request is targeted** (a season, a company type, or a specific company), add searches for it too, such as `<N>卒 冬インターン エンジニア`, `<company> <N>卒 インターン`, or `<company type> 早期選考 <N>卒`.
4. **Filter** with the profile:
   - Year: the target mentions the user's 卒 year, 全学年, or nothing. Drop anything explicitly for other years.
   - Type: a new grad or intern listing, not 中途.
   - Role: matches the profile's roles. Be generous with general "エンジニア" listings.
   - Language/visa: if the user isn't business-level in Japanese, flag (don't drop) listings that require 日本語選考.
   - Open: deadline ≥ today, or 通年 / rolling.
5. **Dedupe** against `.radar/seen.txt` (or its mapped path) and the URLs already in `openings_feed.md`. One program often shows up in several sources (and under several entry links); merge those rows and keep the most official link.
   - Dedupe key: the most official URL. For sources with no links (e.g. Avalon), use `<source>:<deadline>:<company>:<program>`, such as `avalon:2026-10-25:テルモ:冬インターン`.
   - If sources disagree on a deadline, show the earlier one and mark it `待核实` / `unverified` until the official page confirms it.
6. **Verify the important ones.** For anything due within 14 days, or at a watchlist company, open the official page or the aggregator detail page and confirm the deadline and target year. Mark everything else `(aggregator)` in the notes.
7. **Write** a new dated section to `openings_feed.md` (format below), append the new URLs to the seen file, and summarize in chat.

### Chat summary format
- Group by urgency: **Due within 7 days**, **Due this month**, **Later / rolling**.
- For each item: deadline, company, program (as a link), and one line of why it fits.
- End with: how many items were found and from which sources, what's new versus already known, and anything you couldn't verify.
- Point out **companies not on the watchlist** that showed up several times or look like a strong fit. That's the "you were missing these" signal.

## Feed format (`openings_feed.md`)

**Check every link before it goes in.** Aggregators keep closed postings for months, and a 404 in the feed wastes the user's time:

```
python3 -I <skill>/scripts/check_links.py <url> [<url> ...]      # new links
python3 -I <skill>/scripts/check_links.py --md openings_feed.md --only-bad   # whole feed
```

- `dead` (404/410, bounced to the site top) or `closed` (page says the posting is closed): don't add it. If the row is already in the feed, remove that link, and remove the row if no link is left.
- `partial`: the page has "受付終了" wording somewhere, often only for past sessions. Read the snippet; keep the row if the round you list is still open, and name that round in the notes.
- `unknown` (403, JS-only page, login wall): look at it another way (WebFetch, browser) or keep it with ⚠.
- A deadline before today means expired: don't add it, and delete such rows on every run.

Keep two parts, **インターン** and **本選考**, each with a table sorted by deadline and a table for 通年 / no deadline. Insert new rows in place rather than appending dated sections. Split a row that mixes both kinds into one row per part:

```markdown
# インターン
## インターン · 有截止日期
| 截止 | 公司 | 项目 | 类型 | 备注 |
|---|---|---|---|---|
| 11/24 | 日立製作所 | [冬季インターン Bコース](url) | インターン | 1–2月・2週間… |
## インターン · 通年 / 没写截止日期
| 公司 | 项目 | 类型 | 备注 |

# 本選考
## 本選考 · 有截止日期
| 截止 | 公司 | 项目 | 备注 |
## 本選考 · 通年 / 没写截止日期
| 公司 | 项目 | 备注 |
```

- Column headers and notes are in the record language. Replace `|` inside cells with `/`.
- インターン 类型 values: `インターン` · `就業型インターン` · `ハッカソン`. Put `早期選考` with 本選考; put `イベント` with インターン only when it is a selection route.
- Mark watchlist companies (e.g. ⭐) in the company cell instead of keeping a separate table.
- Note the source in the notes when it isn't the official page (`外資就活`, `magic`, `agent:<name>`), and write `未確認` when you couldn't verify the deadline on the official page.

If the user already has a different feed layout, adapt to it, but keep the link check and the expiry pruning.

## Daily mode (non-interactive)

Nobody is watching, so every permission prompt is a dead end. Setup lives in `assets/automation/` (see onboarding.md).

- **Don't spawn subagents.** In unattended runs they often die when the machine sleeps or stall without recovery. Call WebSearch / WebFetch directly, a few at a time.
- **Run scripts with exactly the command form the allowlist names** (the same path, relative or absolute). A different spelling of the same path triggers an approval prompt and fails.
- Don't read large files whole. Use the fetch script's `--seen` output instead of reading the JSON.

Same as Sweep, with these changes:
- Report only rows whose dedupe key is not in the seen file.
- Also run **Watch** for the watchlist companies.
- Prune the feed (expired rows, then `check_links.py --md openings_feed.md --only-bad`) before adding new rows.
- Run the **deadline radar** and include items due within 3 days in the notification.
- Append to `.radar/run_log.txt`: `<date> <time> new=<N> due3d=<M>`.
- If N > 0 or M > 0, send a desktop notification. On macOS, use `osascript -e 'display notification "<msg>" with title "shukatsu-radar"'` and strip quotes from the message.
- Don't touch `applications.md`. Keep the chat output to a short log line.

## Deadline radar

Collect every future deadline from `openings_feed.md` (rows that haven't been struck through or marked 済/skip) and from `applications.md` (status 待投递 / not yet submitted). Sort them and show:
- 🔴 ≤ 3 days · 🟡 ≤ 7 days · ⚪ ≤ 30 days
- For multi-phase programs (第1期/第2期), show the next phase only.

## Agent email import

1. Extract each opening from the pasted or fetched email: company, program, type, deadline, link, target year, and the agent's name.
2. Agent emails often include **ES/面接 slots or 特別選考 routes** that aren't public. Mark those `agent:<name> (非公開ルート)`, because they're high value.
3. Filter, dedupe and append to the feed as in a Sweep, with source `agent:<name>`.
4. Skip pure marketing (seminars on 就活 itself, 自己分析 workshops) unless the user asks for them.

## After discovery

Ask whether the user wants to promote any items to `applications.md`; see tracking.md. Don't promote anything automatically.
