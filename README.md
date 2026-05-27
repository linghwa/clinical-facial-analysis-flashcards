# Clinical Facial Analysis • Medical Aesthetic English

Simple, zero-dependency Python CLI flashcard app for studying precise English terminology used in clinical facial analysis (from references such as Meneghini’s *Clinical Facial Analysis* and related aesthetic literature).

## Features

- Add your own cards with front/back + tags (e.g., `periorbital`, `nasal`, `analysis`)
- Review sessions with lightweight spaced repetition (SM-2 inspired)
- Due cards calculated from last review + interval
- Progress stats + tag breakdown
- Search across terms, definitions, and tags
- Everything saved automatically to `flashcards.json` (portable)

## Run

```bash
cd /Users/christinaho/projects/clinical-facial-analysis-flashcards-wt
python flashcards.py
```

On first run with an empty deck you’ll be offered 10 starter cards covering core concepts (Frankfort plane, vectors, canthal tilt, nasolabial angle, etc.).

No installation or virtualenv required — pure Python 3.

## Controls (during review)

- `1` = Again (reset to tomorrow)
- `2` = Hard
- `3` = Good
- `4` = Easy
- `q` = Quit session early (progress is saved)

## Data

- `flashcards.json` — your entire deck + review history (safe atomic writes)
- Feel free to edit the JSON directly or move it between machines.

## Recommended workflow for the book

1. Read a section/chapter.
2. Add the key terms/phrases you want to master as cards (use the book’s exact wording on the back).
3. Tag by region (`forehead`, `periorbital`, `nasal`, `lips`, `chin`, `analysis`, …).
4. Run short daily review sessions.

## Future ideas (not implemented)

- Export Anki CSV / APKG
- Chapter / source field per card
- Image support (local paths)
- Dark mode / richer TUI (Textual)

## License

MIT — use freely for your own study.

---

Worktree: `feature/flashcard-app`  
Primary: `/Users/christinaho/projects/clinical-facial-analysis-flashcards`
