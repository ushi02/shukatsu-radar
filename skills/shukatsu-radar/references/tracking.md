# Application tracking

## Files

- `applications.md`: one row per company or program the user decided to pursue. Keep it scannable; put details in the company note.
- `companies/{Company}.md`: research, status timeline, notes. Name the file with the company's own name: Japanese companies in Japanese (`サンプル株式会社.md`), foreign ones by their common English name (`Amazon.md`). Don't romanize or translate.
- If the workspace has `companies/_template.md`, use it. Otherwise use:

```markdown
# {Company}

- 职位 / Program:
- 渠道 / Channel:
- Links:

## 状态时间线 / Timeline
- YYYY-MM-DD: …

## 公司调研 / Research
（see research.md）

## Notes
```

## applications.md header (if creating)

```markdown
| 公司名 | 职位 | 渠道 | 投递日期 | 当前状态 | 截止 | 最近更新 | 笔记 |
|---|---|---|---|---|---|---|---|
```

Status values: `待投递` `已投递` `書類選考中` `適性検査` `一次面接` `二次面接` `最終面接` `内定` `不合格` `辞退` `暂缓`. Localize these to the record language if needed, but keep the set small.

## Operations

- **Promote from feed:** the user picks an item in `openings_feed.md`. Add a row to `applications.md` (status `待投递`, with the deadline), create or update the company note, and mark the feed row with `→ applied-list` in its notes.
- **Add a company:** create the note from the template, add the row, and write the first timeline entry.
- **Update status:** update **both** the table row (status + 最近更新) **and** the timeline in the note. Record any detail the user mentions, like "HR said results next week".
- **Progress overview:** count rows by status and list upcoming deadlines (reuse the Deadline radar).
- **Resume versions:** if the workspace has `resumes/versions.md`, log new resume versions there (version, file, date, type, target, changes). Don't write resume content unless asked.

Interview logging is intentionally out of scope.
