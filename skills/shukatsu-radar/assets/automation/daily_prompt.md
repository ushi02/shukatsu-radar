This is the scheduled daily run (non-interactive; nobody reads the output live). Working directory: `<WORKDIR>`.

Use the shukatsu-radar skill in **Daily mode**:

1. Read `<SKILL_DIR>/SKILL.md`, `references/discovery.md` and `references/sources.md`, then `profile.md` (graduation year, roles, watchlist, sources and File map all come from the profile).
2. Magic spreadsheet: run exactly
   `python3 -I <SKILL_DIR>/scripts/fetch_notion_db.py "<magic URL from profile.md>" --grad <N> --open --deadline-after <today> --compact --seen <seen file> --seen openings_feed.md --out .radar/magic_latest.json`
   and work from the rows it prints. Then the aggregators and the watchlist, as discovery.md says.
3. Call WebSearch / WebFetch directly. Don't spawn subagents.
4. Append new items to `openings_feed.md` as a dated section (skip the section if nothing is new), and add their dedupe keys to the seen file.
5. Deadline radar: put items due within 3 days in the notification.
6. Append `<date> <time> new=<N> due3d=<M>` to the run log.
7. If N > 0 or M > 0, send a notification (macOS: `osascript`, title "shukatsu-radar", no quotes in the message).
8. Don't edit `applications.md`. Don't make anything up.
<!-- Add watch-specific notes below, e.g. a page that can't be fetched and must be watched via WebSearch. -->
