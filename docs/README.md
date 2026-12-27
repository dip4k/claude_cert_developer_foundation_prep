# 🌐 Local Study Wiki & Practice Exam Simulator (`CCDV-F`)

This folder powers the live Study Wiki & Exam Simulator (**`50` Study Wiki pages** and **`627` practice exam questions**).

## Features

- **Study Wiki (`50 pages`):**
  - Open **Suite Home**, **Learning Action Plan**, or **📘 Master Notes** from the topbar or expanded **Overview & Blueprint** sidebar section.
  - **Per-Page Study Notes (`📝 My Notes`):** Save personal reminders and exam traps per page in browser `localStorage`.
  - Syntax-highlighted code, interactive **Mermaid** diagrams, live **Pyodide** notebook cells, full-text search (`Ctrl+K` or `/`), and one-click domain drill buttons.
- **Simplified Exam Simulator (`627 items` across 15 question sets):**
  - **Inline Collapsible Case-Study Exhibits:** Shared-context Case Study mocks (`Mock-Exam-10`–`Mock-Exam-14`) show the brief and referenced code inside a clean collapsible card above the question stem.
  - **Copy for AI Analysis (`🤖 Copy for AI`):** Available on every question card (in both Timed Exam Mode and Practice Mode) plus Results Review—copies the case study, question, options, and (once checked/submitted) the ground-truth rationale for one-paste AI breakdown.
  - **Timed Exam & Study/Practice Modes:** Countdown timer, Question Map, `720` scaled scoring, and **Dec 2026 Parity** tags on `Mock-Exam-11`–`14`.

Full source code and Python verification labs are hosted on [GitHub (`dip4k/claude_cert_developer_foundation_prep`)](https://github.com/dip4k/claude_cert_developer_foundation_prep).

## Updating Content from Markdown & Notebooks

The `.md` and `.ipynb` files in the repository remain the untouched single source of truth. Whenever you add or edit content, regenerate the browser bundles by running:

```powershell
python scripts/build_exam_data.py
python scripts/build_wiki_data.py
```

---

## Hosting on GitHub Pages

You can publish the simulator directly from your GitHub repository in either of two ways:

### Option A: GitHub Actions (Automatic Rebuild on Push)
This repository includes [.github/workflows/pages.yml](../.github/workflows/pages.yml), which automatically runs `python scripts/build_exam_data.py` on every push to `main` and deploys `docs/` to GitHub Pages.

1. Push your repository to GitHub.
2. Open **Settings → Pages** in your GitHub repository.
3. Under **Build and deployment → Source**, select **GitHub Actions**.
4. Push a commit to `main` (or run the **Deploy Exam Simulator to GitHub Pages** workflow manually from the **Actions** tab).

### Option B: Deploy Directly from `/docs` Branch
1. Open **Settings → Pages** in your GitHub repository.
2. Under **Build and deployment → Source**, select **Deploy from a branch**.
3. Choose branch `main` and folder `/docs`, then click **Save**.
