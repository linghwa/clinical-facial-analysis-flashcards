# Clinical Facial Analysis • Medical Aesthetic English

Beautiful **Streamlit web app** + original CLI for studying precise English terminology used in clinical facial analysis (Meneghini and related aesthetic literature).

> **All data lives in `flashcards.json`** — the web and CLI versions are fully compatible.

## Features (both versions)

- Add cards with front/back + tags (`periorbital`, `nasal`, `analysis`, etc.)
- Spaced repetition review (light SM-2 algorithm)
- Due cards + new cards prioritization
- Full progress statistics + tag charts
- Search + filter
- 100% portable `flashcards.json` (safe atomic writes)

---

## 🌐 Web Version (Recommended) — Streamlit

Modern, mobile-friendly interface with beautiful cards and large touch-friendly rating buttons.

### Run the Web App

```bash
cd /Users/christinaho/projects/clinical-facial-analysis-flashcards-wt
pip install streamlit pandas
streamlit run app.py
```

Then open the URL shown in your browser (usually http://localhost:8501).

### Web Features

- **🧠 Review** — Start a session, reveal answers, rate with big **Again / Hard / Good / Easy** buttons
- **➕ Add Card** — Clean form with tag support
- **📋 Browse & Search** — Filter by text or tags, delete cards inline
- **📊 Stats** — Metrics + interactive tag distribution bar chart + recent activity

The UI works excellently on phones and tablets.

---

## 💻 Original CLI Version

Still fully supported and uses the exact same data file.

```bash
cd /Users/christinaho/projects/clinical-facial-analysis-flashcards-wt
python3 flashcards.py
```

## Data

- `flashcards.json` is the single source of truth (used by both web and CLI).
- Safe atomic writes — your progress is never lost.
- You can safely edit the JSON by hand or sync it across devices.

## Recommended workflow for the book

1. Read a section/chapter.
2. Add the key terms/phrases you want to master as cards (use the book’s exact wording on the back).
3. Tag by region (`forehead`, `periorbital`, `nasal`, `lips`, `chin`, `analysis`, …).
4. Run short daily review sessions.

## Future Enhancements (ideas)

- Anki CSV / .apkg export
- Per-card source/chapter field
- Local image support for visual terms
- Dark mode

## License

MIT — use freely for your own study.

---

## 🚀 Deploying to Streamlit Community Cloud

This app is designed to be easily deployed so you can use it from your iPhone (or anywhere) without keeping your computer running.

### Current Deployment Status

- ✅ `app.py` updated with **Export / Import** functionality (see sidebar → Data Management)
- ✅ `requirements.txt` and `runtime.txt` created
- ✅ `seed_data.json` included (11 medical aesthetic terms)
- `flashcards.json` is correctly gitignored (your personal progress stays private)

### Steps to Deploy (Public Repo)

1. **Create a new public GitHub repository** (recommended name: `clinical-facial-analysis-flashcards`)

2. **Initialize git in this folder** (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Streamlit flashcard app"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/clinical-facial-analysis-flashcards.git
   git push -u origin main
   ```

3. Go to [https://share.streamlit.io](https://share.streamlit.io)
4. Click **New app** → Connect your GitHub account
5. Select your repo
6. Set **Main file path** to `app.py`
7. Click **Deploy**

Your app will get a public URL like:
`https://your-username-clinical-facial-analysis-flashcards.streamlit.app`

### After Deployment

- Use the **Data Management** section in the sidebar to:
  - Export your cards as backup
  - Import cards when the app restarts
- On first load in the cloud, click **"Load Sample Medical Terms"** in the sidebar to get the 11 starter cards.

---

**Worktree:** `feature/flashcard-app`  
**Primary repo:** `/Users/christinaho/projects/clinical-facial-analysis-flashcards`
