# ES (エントリーシート)

Two artifacts: a reusable **story bank** (`es/stories.md`) and **per-company ES files** (`es/{Company}.md`). Respect the File map in profile.md, for example `ES/`.

## Story bank (`es/stories.md`)

The user's 段子: concrete experiences that can be adapted to any question. **Only the user supplies facts.** Never invent or embellish an experience, number, or outcome. If a story lacks detail, ask about it.

Format per story:

```markdown
## S1 — <short title> (<period>)
- Tags: 主体性, 課題発見, チームワーク, 技術力, 異文化, 挫折→学び …
- Situation:
- Task / problem:
- Action (what *I* did, specifics):
- Result (numbers if any):
- Learning:
- Fits questions: ガクチカ / 挫折経験 / 強み / 志望動機の原体験 …
- Short versions: 100字: … / 200字: …
- Used in: [[EY]] (2026-10, 志望理由)
```

### Building / growing the bank
- When it's empty, offer to seed it from existing ES files in the workspace. Extract the stories, show them to the user, and save them once confirmed.
- After writing any ES, check whether a new story or a new angle came out of it, and offer to add it.
- Keep a `## Self-PR core` section: 2–3 strengths, each backed by story IDs.

## Writing an ES for a company

1. **Collect the questions**: exact wording, character limit (字数), and deadline. If the user hasn't given them, ask.
2. **Load the context**: the company note (research → culture & values, 求める人物像). If there's no research yet, offer a quick research pass focused on values and the role (research.md, sections 1, 5 and 6).
3. **Pick the stories**: propose 1–2 story IDs per question and explain the fit with the company's values, in one line each. Let the user choose or confirm.
4. **Draft** in natural business Japanese (unless the ES is in English):
   - 結論ファースト: the first sentence answers the question.
   - Echo 1–2 of the company's value keywords naturally, without copy-pasting the slogan.
   - 志望動機 structure: 原体験 → why this industry or role → **why this company specifically** (something only they do) → what I'll contribute.
5. **Checklist** before handing it over:
   - [ ] Within the 字数 limit and at 90–100% of it (count with Python if it's close)
   - [ ] です・ます consistent; 貴社 in writing (not 御社)
   - [ ] No claims beyond the story bank's facts
   - [ ] Consistent with earlier ES (same story = same facts and numbers; check the "Used in" entries)
   - [ ] Answers *this* company's "why us", and doesn't read as a copy of another company's answer
6. **Save** to `es/{Company}.md`: the question, the limit, the final answer, the date, and the status (draft / submitted). Update the stories' `Used in` entries.

## Polishing an existing draft
Point out structure issues first, then wording. Give a revised version plus a short diff explanation. Keep the user's voice. Don't rewrite into generic 就活 prose.
