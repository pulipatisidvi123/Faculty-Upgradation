# Capacity Building, Performance Assessment and Motivation Driven Tool for Faculty Upgradation (`PRJ_131`)

An integrated full-stack web platform and machine-learning analytics system for continuous higher-education faculty performance evaluation, automated skill-gap diagnosis, explainable course recommendation, and motivation-driven gamified capacity building.

**Project Team (B.Tech CSE, Presidency University, Bengaluru):**
- **Pulipati Sai Sidvi Sree** (`20231COM0015`)
- **T Venkata Koushik Reddy** (`20231COM0020`)
- **C Deepak** (`20231COM0063`)

**Under the Guidance of:**
- **Mr. Laxman**, Professor of Practice, Presidency School of Computer Science and Engineering

---

## Repository Structure

| Folder | Contents |
| :--- | :--- |
| [`code/`](./code) | Full-stack application (**React 18 + Vite + Tailwind + Chart.js** frontend, **Flask 3 + SQLAlchemy + JWT RBAC + Scikit-Learn** backend, documentation, Docker & batch runners) |
| [`report/`](./report) | Final Project Report (`Faculty_Upgradation_Platform_Project_Report_Updated.docx`) |
| [`ppt/`](./ppt) | Project Review Presentation (`SIDVI_REVIEW_3.pptx`) |
| [`ieee-paper/`](./ieee-paper) | IEEE Conference Research Paper (`Faculty_Upgradation_Platform_IEEE_Paper.pdf`) |

---

## Key Highlights

- **Zero-Inflation Baseline Principle**: Newly registered faculty begin in an explicit unassessed state (`Pending`, `0` marks, empty radar chart) — no scores are fabricated from demographic credentials.
- **Profile-Driven Track Personalization**: Routes faculty to *Foundation* vs. *Advanced Academic Leadership & Research* tracks without biasing scores.
- **Deterministic 40:30:20:10 Weighted Scoring**: Teaching (`40%`), Research (`30%`), Training & Upskilling (`20%`), and Institutional Activities (`10%`).
- **Explainable ML & Skill-Gap Recommendations**: Identifies competency gaps and prescribes targeted upskilling modules with clear score-deficit rationales.
- **Gamified Capacity Building**: Tracks semester goals, development points, and milestone badges.

See [`code/README.md`](./code/README.md) for local setup, API routes, and testing instructions.
