This is the scheduled daily run (non-interactive; nobody reads the output live). Working directory: `<WORKDIR>`.

Use the shukatsu-radar skill in **Daily mode**:

1. Read `<SKILL_DIR>/SKILL.md`, `references/discovery.md` and `references/sources.md`, then `profile.md` (graduation year, roles, watchlist, sources and File map all come from the profile).
2. Magic spreadsheet: run exactly
   `python3 -I <SKILL_DIR>/scripts/fetch_notion_db.py "<magic URL from profile.md>" --grad <N> --open --deadline-after <today> --compact --seen <seen file> --seen openings_feed.md --out .radar/magic_latest.json`
   and work from the rows it prints. Then the aggregators and the watchlist, as discovery.md says.
3. Call WebSearch / WebFetch directly. Don't spawn subagents.
4. Before writing, run `python3 -I <SKILL_DIR>/scripts/check_links.py <url> ...` on every new link. Skip `dead`/`closed` links and anything whose deadline has passed; read the snippet for `partial`; keep `unknown` with a ⚠. Then add new items to `openings_feed.md` as discovery.md's Feed format says, and add their dedupe keys to the seen file (dead links too, so they aren't retried).
4b. Prune the feed: delete rows whose deadline is before today, then run `python3 -I <SKILL_DIR>/scripts/check_links.py --md openings_feed.md --only-bad` and remove links that come back `dead`/`closed` (drop the row if no link is left).
5. Deadline radar: put items due within 3 days in the notification.
6. Append `<date> <time> new=<N> due3d=<M>` to the run log.
7. If N > 0 or M > 0, send a notification (macOS: `osascript`, title "shukatsu-radar", no quotes in the message).
8. Don't edit `applications.md`. Don't make anything up.
<!-- Add watch-specific notes below, e.g. a page that can't be fetched and must be watched via WebSearch. -->
