# Deployment Checklist: Streamlit Community Cloud

**Goal**: Get the flashcard app running publicly so you can use it on your iPhone (and anywhere) without keeping your Mac running.

**Estimated Time** (with guidance):
- **Best case**: 20–30 minutes of active work
- **Realistic case**: 35–50 minutes (including learning curve + any GitHub hiccups)

---

## Pre-Deployment (Already Done)

- [x] Streamlit app created (`app.py`)
- [x] Export / Import functionality added
- [x] `requirements.txt` created
- [x] `runtime.txt` created
- [x] `.streamlit/config.toml` created
- [x] `seed_data.json` created (11 medical terms)
- [x] Deprecation warnings fixed
- [x] README updated with instructions

---

## Step-by-Step Deployment (What’s Left)

### 1. Create GitHub Repository (5–8 min)

1. Go to [https://github.com/new](https://github.com/new)
2. Repository name: `clinical-facial-analysis-flashcards` (recommended)
3. **Visibility**: Public
4. **Do NOT** initialize with README, .gitignore, or license
5. Click **Create repository**

### 2. Connect Local Project to GitHub (8–12 min)

Run these commands in the project folder:

```bash
cd /Users/christinaho/projects/clinical-facial-analysis-flashcards-wt

# Stage all the new deployment files
git add .

# Commit the Streamlit version + deployment files
git commit -m "Add Streamlit web app + deployment files

- Full web version with Review, Add, Browse, Stats
- Export/Import functionality for data persistence
- Ready for Streamlit Community Cloud"

# Rename current branch to main (recommended)
git branch -M main

# Add your GitHub repo as remote (replace with your actual URL)
git remote add origin https://github.com/YOUR_USERNAME/clinical-facial-analysis-flashcards.git

# Push the code
git push -u origin main
```

**Note**: You are currently on a worktree. This should still work, but if you run into issues, we can move the code to the primary repo folder instead.

### 3. Deploy on Streamlit Community Cloud (5–10 min)

1. Go to [https://share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click **New app**
4. Select:
   - Repository: your new repo
   - Branch: `main`
   - Main file path: `app.py`
5. Click **Deploy**

First deployment usually takes 2–4 minutes.

### 4. First Use on iPhone (5 min)

1. Open the URL provided by Streamlit Cloud on your iPhone (Safari recommended).
2. On first load, go to the sidebar → **Data Management** → click **"Load Sample Medical Terms"**.
3. Start using the app normally.
4. **Important**: Use the **Export** button regularly to back up your cards.

---

## Time Breakdown (Realistic)

| Phase                          | Estimated Time | Notes |
|--------------------------------|----------------|-------|
| Creating GitHub repo           | 5–8 min        | Fast if logged in |
| Git commands + first push      | 8–12 min       | Depends on Git familiarity |
| Streamlit Cloud deployment     | 5–10 min       | Includes first build |
| Testing on iPhone + learning Export/Import | 5–10 min | One-time learning |
| **Total**                      | **20–40 min**  | With good guidance |

---

## Common Time Wasters

- GitHub authentication problems (SSH keys, 2FA)
- Forgetting to push the latest changes
- First-time confusion with Streamlit Cloud UI
- Not realizing you need to use Export/Import after deployment

---

## After Successful Deployment

- You will have a permanent public link (e.g. `https://yourname-clinical-facial-analysis-flashcards.streamlit.app`)
- You can access it from any device (iPhone, iPad, another computer)
- No need to keep your Mac running
- Use Export frequently as backup

---

**Next Action**: When you're ready tomorrow, just say something like:

> "Let's start the deployment" or "Help me create the GitHub repo now"

I will walk you through each step with copy-paste commands.