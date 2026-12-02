# PRJ_131 — Capacity Building, Performance Assessment and Motivation Driven Tool for Faculty Upgradation

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![Stack](https://img.shields.io/badge/Stack-React%20%7C%20Flask%20%7C%20MySQL%20%7C%20Scikit--Learn-blue.svg)]()
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)]()
[![Tests](https://img.shields.io/badge/Tests-100%25%20Passing-success.svg)]()

An integrated enterprise academic web platform designed to streamline faculty professional development, automate multi-category performance assessments, identify diagnostic skill deficits, run statistical machine learning predictions, deliver explainable course recommendations, and motivate continuous career growth through structured gamification.

---

## 1. System Architecture & Complete Flow

```
   ┌───────────────┐
   │     LOGIN     │ (Role-based JWT Authentication)
   └───────┬───────┘
           │
           ▼
   ┌──────────────────┐
   │ PROFILE & DATA   │ (Maintain Qualifications, Experience & 12 Skill Domains)
   └───────┬──────────┘
           │
           ▼
   ┌──────────────────────┐
   │  CAPACITY BUILDING   │ (FDPs, Workshops, Certifications, Conferences)
   └───────┬──────────────┘
           │
           ▼
   ┌──────────────────────────┐
   │  PERFORMANCE ASSESSMENT  │ (Teaching 40%, Research 30%, Training 20%, Activities 10%)
   └───────┬──────────────────┘
           │
           ▼
   ┌──────────────────────┐
   │   AI/ML ANALYSIS     │ (Scikit-Learn Random Forest Pipeline Predicts Needs)
   └───────┬──────────────┘
           │
           ▼
   ┌──────────────────────┐
   │   RECOMMENDATIONS    │ (Explainable AI Course Matching & Skill Gap Alignment)
   └───────┬──────────────┘
           │
           ▼
   ┌──────────────────────┐
   │ MOTIVATION & REWARDS │ (Points Ledger, Automated Badges, Semester Goals)
   └───────┬──────────────┘
           │
           ▼
   ┌───────────────────┐
   │    DASHBOARDS     │ (Faculty Personal Radar/Trends & University Admin KPIs)
   └───────┬───────────┘
           │
           ▼
   ┌──────────────────────┐
   │ FACULTY UPGRADATION  │ (Continuous Professional Excellence & Accreditation)
   └──────────────────────┘
```

---

## 2. Technology Stack

- **Frontend**: React 18, Vite, JavaScript, Tailwind CSS, Lucide Icons, Recharts (Radar, Line, Bar, Pie charts), Axios, React Router v6.
- **Backend**: Python 3.10+, Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS, Werkzeug Security.
- **Database**: MySQL 8.0 (with automated local SQLite zero-dependency fallback for rapid testing).
- **AI/ML & Analytics**: Python, Scikit-Learn, Pandas, NumPy, Joblib (Random Forest, Decision Tree, Logistic Regression comparison).
- **Containerization**: Docker, Docker Compose (Multi-stage React build, Gunicorn WSGI, MySQL 8.0).

---

## 3. Pre-Seeded Demonstration Credentials

The database seeder automatically initializes realistic accounts across all three tiers:

| Role | Email Address | Password | Details |
|---|---|---|---|
| **Super Admin** | `superadmin@university.edu` | `Admin@123` | System Settings, User Activation, Create Admins |
| **Admin 1** | `admin1@university.edu` | `Admin@123` | Dean Academics (Directory, Analytics, Weights) |
| **Admin 2** | `admin2@university.edu` | `Admin@123` | IQAC Director (Department Audits, Courses) |
| **Faculty 1** | `faculty1@university.edu` | `Faculty@123` | **Dr. Ananya Sharma** (AI&DS) — *Exhibits ML Skill Gap for Demo* |
| **Faculty 2** | `faculty2@university.edu` | `Faculty@123` | Prof. Vikram Aditya (CSE, Cloud Architect) |
| **Faculty 3** | `faculty3@university.edu` | `Faculty@123` | Dr. Sneha Nair (IT, Cyber Security) |
| **Faculty 4** | `faculty4@university.edu` | `Faculty@123` | Dr. Karthik Ramanathan (ECE, IoT Systems) |
| **Faculty 5** | `faculty5@university.edu` | `Faculty@123` | Prof. Rohini Kulkarni (CSE, Data Analytics) |
| **Faculty 6** | `faculty6@university.edu` | `Faculty@123` | Dr. Amitav Ghosh (AI&DS, HOD & NLP Researcher) |
| **Faculty 7** | `faculty7@university.edu` | `Faculty@123` | Prof. Divya Balakrishnan (IT, Web Technologies) |
| **Faculty 8** | `faculty8@university.edu` | `Faculty@123` | Dr. Pradeep Chandran (ECE, 5G Wireless) |
| **Faculty 9** | `faculty9@university.edu` | `Faculty@123` | Prof. Sandhya Menon (CSE, Software Engg) |
| **Faculty 10** | `faculty10@university.edu` | `Faculty@123` | Dr. Harish Narayanan (AI&DS, Data Science) |

*Note: The login page includes quick 1-click credential autofill buttons for immediate testing.*

---

## 4. End-to-End Demonstration Walkthrough

Follow these 29 verification steps to demonstrate full system capability:

1. **Login as Faculty**:
   Open `http://localhost:3000/login` and select **Faculty** (`faculty1@university.edu` / `Faculty@123`).
2. **View Faculty Profile**:
   Navigate to **Profile**; update research interests and bio.
3. **Inspect Skill Proficiencies & Gaps**:
   Navigate to **Skills & Gaps**. Observe that *Machine Learning Algorithms* is at **38/100** and flagged as **HIGH PRIORITY GAP**.
4. **Adjust Skill Slider**:
   Slide any skill proficiency to 75+ to test real-time classification upgrade to *Advanced*.
5. **Submit Assessment**:
   Navigate to **Performance Assessment**. Submit teaching feedback, research publication metrics, and departmental activity hours.
6. **Automated Calculation Engine**:
   System computes Teaching ($40\%$), Research ($30\%$), Training ($20\%$), and Activity ($10\%$) scores, and maps to the performance tier (e.g. *Very Good*).
7. **Dashboard Real-Time Update**:
   Navigate to **Dashboard**. Observe the 4-dimensional Radar chart, historical growth line chart, and detected skill gaps.
8. **View AI Recommendations**:
   Navigate to **AI Recommendations**. Notice *Applied Machine Learning with Scikit-Learn* recommended specifically because *Machine Learning skill is at 38/100*.
9. **Accept Course Recommendation**:
   Click **Accept & Enroll**. The course is immediately enrolled into Capacity Building.
10. **Track Capacity Building**:
    Navigate to **Capacity Building**. Click **Update Progress** and mark the course as *Completed* with score $90/100$.
11. **Verify Automated Skill Boost & Points**:
    Completing the course automatically boosts the targeted skill proficiency and credits $+50$ motivation points.
12. **Create Development Goal**:
    Navigate to **Development Goals**. Create a semester goal (e.g. *Publish 1 SCI Journal Paper*).
13. **Complete Goal**:
    Open the goal, slide progress to $100\%$, and save. The system immediately awards $+75$ points and unlocks the **Goal Achiever** badge.
14. **Inspect Trophy Room**:
    Navigate to **Badges & Rewards**. View unlocked badges and verified points history ledger.
15. **Export Faculty Report**:
    Navigate to **Reports & Export**. Download the complete faculty portfolio as a structured CSV or click **Print Report** for official accreditation documentation.
16. **Login as Administrator**:
    Sign out and log in as **Admin** (`admin1@university.edu` / `Admin@123`).
17. **University Analytics Dashboard**:
    View total faculty count, institutional averages, performance tier distribution pie chart, and common university-wide skill deficits.
18. **Search and Filter Faculty**:
    Navigate to **Faculty Directory**. Filter by department (AI&DS), performance tier (*Very Good*), or skill gap keyword (*Machine Learning*).
19. **Faculty Deep-Dive Audit**:
    Click **Audit View** on Dr. Ananya Sharma to inspect her full radar metrics, training portfolio, and machine learning upgradation cluster.
20. **Department Analytics**:
    Navigate to **Department Analytics**. Compare average Teaching, Research, Training, and Activity scores across CSE, AI&DS, ECE, and IT.
21. **Course Repository Management**:
    Navigate to **Manage Courses**. Add a new training course and map competencies.
22. **Configure Performance Formula Weights**:
    Navigate to **Performance Weights**. Adjust the weights (e.g., Teaching $35\%$, Research $35\%$, Training $20\%$, Activities $10\%$) ensuring they sum to $100\%$, and save.
23. **Toggle Leaderboard Privacy**:
    Toggle the public faculty leaderboard switch and verify adherence to university privacy requirements.
24. **Export University Dataset**:
    Navigate to **University Reports** and download the comprehensive institution-wide CSV overview.
25. **Login as Super Administrator**:
    Sign out and log in as **Super Admin** (`superadmin@university.edu` / `Admin@123`).
26. **User Account Governance**:
    Navigate to **User Management**. Disable/enable an account or create a new administrator.
27. **Security Audit Logs**:
    Navigate to **System Settings & Audit** to view immutable audit logs recording logins, profile updates, score calculations, and administrative changes.

---

## 5. Local Setup Instructions

### 5.1 Backend Setup
```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
flask init-db
flask seed-db
flask train-ml
python app.py
```
*Backend runs on `http://localhost:5000`.*

### 5.2 Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
*Frontend runs on `http://localhost:3000`.*

### 5.3 Automated Testing
```bash
# Run pytest or standalone runner:
python backend/tests/run_tests.py
```

---

## 6. Docker Multi-Container Deployment

```bash
docker compose up --build
```
This boots:
- `faculty_mysql_db`: MySQL 8.0 on port `3306` with persistent volume.
- `faculty_backend_api`: Flask Gunicorn on port `5000` (auto initializes, seeds, and trains ML model).
- `faculty_frontend_ui`: React Nginx on port `3000`.

---

## 7. Documentation Index

Comprehensive documentation is available in the `docs/` folder:
- [`docs/architecture.md`](docs/architecture.md): High-level architecture, data flows, and subsystem design.
- [`docs/database.md`](docs/database.md): Entity-relationship diagram and 22+ normalized table schemas.
- [`docs/api.md`](docs/api.md): REST API endpoints, request/response specifications, and error codes.
- [`docs/ml.md`](docs/ml.md): Machine learning pipeline, model comparisons, and synthetic benchmark disclaimer.
- [`docs/testing.md`](docs/testing.md): Automated test suite matrix and verification results.
- [`docs/deployment.md`](docs/deployment.md): Local, Docker, and cloud production deployment guidelines.

---

## 8. Final 100% Completion Checklist

- [x] Authentication & JWT issuance
- [x] Faculty registration
- [x] Admin authentication
- [x] Super Admin management
- [x] Role-based access control (RBAC)
- [x] Faculty profile management
- [x] 12 standard skill categories with proficiency sliders (0–100)
- [x] Teaching data tracking & normalization
- [x] Research publications & grants tracking
- [x] Training records & capacity building
- [x] Institutional & academic activities
- [x] Automated weighted performance assessment engine
- [x] Administrator-configurable performance weights
- [x] Historical performance snapshots & improvement percentages
- [x] Interactive Faculty Dashboard with Recharts Radar & Trends
- [x] Interactive Admin Dashboard with KPIs & Distributions
- [x] Department analytics & cross-comparison
- [x] Prioritized skill-gap detection (High, Medium, Low)
- [x] Real Machine Learning model pipeline (Random Forest vs Decision Tree vs Logistic Regression)
- [x] Empirical ML evaluation metrics (Accuracy, Precision, Recall, F1)
- [x] Personalized AI course recommendations with explainable rationales
- [x] Capacity-building course enrollment & progress tracking
- [x] Development goals creation & tracking
- [x] Automated criteria-driven badges
- [x] Configurable points & motivation rewards ledger
- [x] Privacy-governed faculty leaderboard
- [x] Real-time notification center
- [x] System feedback module
- [x] Downloadable CSV reports & printable portfolio view
- [x] Comprehensive security audit logging
- [x] Input validation & error boundaries
- [x] Automated unit and integration test suite
- [x] Multi-container Docker & Docker Compose setup
- [x] Complete documentation in `docs/` and `README.md`
