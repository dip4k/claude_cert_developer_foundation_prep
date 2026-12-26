# 🌐 Local Study Wiki & Practice Exam Simulator (`CCDV-F`)

This folder contains a zero-dependency static web application that turns the entire repository—all **study guides (`D1`–`D8`), scenarios, deep dives, cheat sheets, refreshers, Jupyter notebooks, and 592 practice exam questions**—into an interactive Study Wiki and Exam Simulator.

## Features

- **Full Study Wiki:**
  - Navigate **Overview & Blueprint**, **Domain Study Guides (`D1`–`D8`)**, **Scenarios & Deep Dives**, **Diagnostics, Cheat Sheets & Refreshers**, **Practice Notebooks (`D1`–`D8`)**, and **Agent Patterns & Capstone**.
  - Full-text sidebar search, auto-generated **On This Page** table of contents, rendered `.ipynb` code/output cells, Mermaid diagram support, and internal `.md` link routing.
  - One-click **Practice D1–D8 Questions →** button on every domain study guide.
- **Exam Simulator (Two Modes + Split-Pane Case Studies):**
  - **Pearson VUE Split-Pane Layout:** Shared-context Case Study mocks (`Mock-Exam-10`, `Mock-Exam-11`, `Mock-Exam-12`, `Mock-Exam-13`) automatically render a sticky left scrollable pane for architectural briefs, traces, and syntax-highlighted code snippets (with a per-cluster constraint scratchpad) alongside the right pane for questions and options.
  - **Timed Exam Mode:** Countdown timer (`60` min for 35-item sprints, `120` min for 70-item full-length simulations), question-grid navigator, **Flag for Review**, and answers hidden until **Submit Exam**.
  - **Study / Practice Mode:** Instant **Check Answer** button per question revealing **Why Correct**, **Why Other Options Are Incorrect**, and **Exam Hint**.
- **Custom Domain & Cluster Drills:** Practice all questions for any single domain (`D1`–`D8`) or launch the **Core Cluster Drill (`D6+D4+D2`)** across the entire 592-item pool.
- **Scaled Scoring:** Mirrors `score_mock_exam()` in [cert_diagnostics.py](../cert_diagnostics.py) (`100–1,000` scale, `720` passing benchmark) with a per-domain accuracy breakdown and filterable review (`All`, `Incorrect Only`, `Flagged Only`).
- **Offline & Persistent:** Saves in-progress sessions, attempt history, and Light/Dark theme preference in browser `localStorage`.

---

## Running Locally

### Option 1: Local HTTP Server (Recommended)
From the repository root, start Python's built-in static server:

```powershell
python -m http.server 8000 --directory docs
```

Then open `http://localhost:8000` in your browser.

### Option 2: Open Directly (`file://`)
Because question data is bundled in `docs/exams-data.js`, you can also open [index.html](./index.html) directly in Chrome, Edge, or Firefox without running any server.

---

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
