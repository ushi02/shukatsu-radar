# Source registry

What works, what doesn't, and how to read each source. Statuses were last verified on the date shown. If a source behaves differently now, update this file.

## Tier 1 — structured, broad (use first)

### 魔法のスプレッドシート (Notion database) — verified 2026-10-17
- A crowd-curated database of 新卒 tech events, internships and 本選考, mostly engineering roles. The 2026 edition has about 460 rows; roughly 160 were open to 28卒 in mid-October.
- **The URL changes every year.** Read the current one from `profile.md`. If it's missing or stale (the title's year has rolled over, or the deadlines are all in the past), WebSearch `魔法のスプレッドシート <year> 就活 notion` or ask the user.
- Notion pages render client-side, so **WebFetch returns an empty shell**. Use the script instead:
  ```
  python3 -I <skill>/scripts/fetch_notion_db.py "<url>" --grad 28 --open --deadline-after <today> \
      --compact --seen <seen file> --seen openings_feed.md --out <scratch>/magic.json
  ```
  `--seen` (repeatable) drops rows whose links already appear in those files and prints the rest one per line (`deadline | company | event | type | link`). `--compact` keeps only the main columns, which cuts the file from ~500KB to ~20KB. Rows without a title (blank drafts, and one row in 2026 that held an applicant's résumé in hidden columns) are skipped automatically. If you ever see personal data in a source, don't copy it anywhere and tell the user.
  The output includes `_company` (auto-detected; in the 2026 edition the company column is oddly named `freee`) and `_notion` (the row's page URL, which works as a dedupe key). It keeps all columns: イベント名, 種別, 対象者, 締め切り, 募集状況, 職種, 技術スタック, 場所, 待遇, 選考フロー, エントリーはこちらから, HPリンク, 内容…
- Prefer `エントリーはこちらから` / `HPリンク` as the link you show the user, and keep `_notion` for dedupe.
- The script works for **any public Notion database**. If the user brings another shared sheet hosted on Notion, the same command applies.
- A public Google Sheet is easier: `https://docs.google.com/spreadsheets/d/<id>/export?format=csv&gid=<gid>`, fetched with curl.

### 外資就活ドットコム — verified 2026-10-17
- Deadline calendars: WebSearch `外資就活 <N>卒 締切カレンダー <month>`. Articles such as `gaishishukatsu.com/archives/<id>` WebFetch fine and list company, program and deadline, with links to `recruiting_info/view/<id>`.
- Engineer roundup: `【<N>卒】エンジニア・SIer就活まとめ`.
- `recruiting_info/view/<id>` pages WebFetch fine: target year, dates, format, deadline. Some content is members-only and gets cut off, so treat partial pages as partial.
- Covers 日系大手 well (日立, 三菱重工, トヨタ, ドコモ…) and also Web and 外資.

### LabBase就職 — verified 2026-10-17
- Articles like `compass.labbase.jp/articles/<id>` ("<N>卒向け秋冬インターン … 締切") list company, role, period, format and deadline. Strong on 理系 and メーカー.
- `compass.labbase.jp/company/<id>/recruit` lists a company's programs per role with deadlines.

### Avalon 締切カレンダー — verified 2026-10-17
- `avalon-consulting.jp/blog/selection_process_calendar_<N>`: one huge page listing 150+ deadlines over the next ~2 months, across every industry. It WebFetches fine. Note the format: date · company · program.
- Strong on 日系大手, SIer and IT consulting (NRI, フューチャー, TIS, Hitachi group…), which the magic spreadsheet under-covers. It has no links, so find the official page per item, and dedupe with `avalon:<deadline>:<company>:<program>` keys.
- It includes many 説明会 and プレエントリー rows. Drop the 説明会 rows per the profile, but surface プレエントリー / マイページ登録 for big companies as a separate "register now" list. Later announcements only reach registered students.

### 理系ナビ — verified 2026-10-17
- `rikeinavi.com/contents/intern`: an internship deadline calendar for 理系. Good for 日系大手 R&D (NTT R&D, 日揮, みずほ SE…). Some entries are last year's 実績, so check them.

## Tier 2 — useful, partial

- **simenavi.com (締め切りナビ)**: a deadline calendar for 28卒 and 29卒, per company. Fetchable.
- **paiza** `paiza.jp/student/interns?new_graduates_target_year=<YYYY>`: engineer internships. Fetchable but noisy.
- **type就活, internshipguide.jp, nikki.ne.jp (みん就), career-tasu, noahs-ark, reashu**: mostly experience reports and SEO roundups. Use them for context like 優遇 or 倍率, **not** as a source of truth for open programs or deadlines.
- **Company new-grad portals**: these give the best facts, but many don't fetch well (see below). Try `<company> 新卒採用 <N>卒 エンジニア` and `<company> インターン <N>卒`.

## Unreliable — never cite deadlines from these

- **Job re-posting sites** (thenewviews.com, iagora.com and similar): they copy postings from official boards and attach their own "last date". That date is not the employer's deadline. In 2026-10 thenewviews showed "Nov 15" for an Amazon internship whose official deadline was 9/27; the official page was already 404. Use them only to discover a job ID, then check the official page.
- On amazon.jobs, a **404 on a job page usually means the posting is closed**.

## Known non-fetchable (don't waste calls)

| Site | Why | Workaround |
|---|---|---|
| `*.snar.jp`, `*.i-webs.jp`, `mypage.*` (entry systems) | JS / login | Use the company's static recruit page or an aggregator listing |
| `apply.workable.com/<co>/j/<id>` | JS-rendered | WebSearch snippets; aggregator pages often copy the details |
| `amazonwowjapan.splashthat.com` and other DataDome-protected pages | Bot wall | Search for announcements instead |
| `x.com` | Login wall | Optional X module only |
| ワンキャリア, OfferBox, 就活 agent portals | Login | The user pastes or forwards content |

## Optional — user's own accounts (opt-in)

### X/Twitter via Agent-Reach
- https://github.com/Panniantong/Agent-Reach (MIT). Its `twitter-cli` backend replays X's **web-client endpoints** using the user's browser cookies (`auth_token`, `ct0`, exported with Cookie-Editor). No paid API is involved.
- **Risk:** this violates X's ToS and can get the account suspended. Recommend a secondary account. The cookies grant full account access; they're stored in `~/.agent-reach/config.yaml`.
- Use it only if `profile.md` has `x_monitoring: on` and `agent-reach doctor` reports Twitter OK. Monitor the recruiting accounts listed in the profile (e.g. `@<company>_recruit`), and keep only posts that announce programs with a deadline or entry link.
- Without it, a lighter alternative is WebSearch `site:x.com <company> 28卒 インターン`, which catches some public posts through search snippets.

### Gmail import
- Use it only if `gmail_import: on` and a Gmail tool or connector is actually available in the session. Search by the sender filters in the profile for the last N days, then process each email per discovery.md → "Agent email import".
