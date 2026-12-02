# Architecture & Design Specification - PRJ_131

## Project Title
**Capacity Building, Performance Assessment and Motivation Driven Tool for Faculty Upgradation**

---

## 1. High-Level Architectural Diagram

```
                              ┌─────────────────────────────────────────┐
                              │           React Frontend                │
                              │  (Vite + React Router + Recharts +      │
                              │   Tailwind CSS + Lucide Icons)          │
                              └────────────────────┬────────────────────┘
                                                   │
                                                   │ HTTPS / REST (JWT Bearer Auth)
                                                   ▼
                              ┌─────────────────────────────────────────┐
                              │            Flask REST API               │
                              │  (Blueprints, JWT-Extended, CORS,       │
                              │   Validation, Marshmallow/Schemas)      │
                              └──────┬─────────────┬─────────────┬──────┘
                                     │             │             │
              ┌──────────────────────┘             │             └──────────────────────┐
              ▼                                    ▼                                    ▼
┌───────────────────────────┐        ┌───────────────────────────┐        ┌───────────────────────────┐
│     MySQL 8.0 / SQLite    │        │      AI/ML Pipeline       │        │  Recommendation Engine &  │
│  Relational Database      │        │  (Scikit-Learn, Pandas,   │        │     Gamification Hub      │
│  - 22+ Normalized Tables  │        │   Random Forest, Logistic │        │  - Prioritized Skill Gaps │
│  - Foreign Keys & Indexes │        │   Regression & Metrics)   │        │  - Badges & Points Engine │
└───────────────────────────┘        └───────────────────────────┘        └───────────────────────────┘
```

---

## 2. Component Breakdown

### 2.1 React Frontend
- **Framework**: React 18, Vite, JavaScript, Tailwind CSS.
- **Routing**: Client-side single-page routing using `react-router-dom` v6 with `ProtectedRoute` guards enforcing role permissions (`FACULTY`, `ADMIN`, `SUPER_ADMIN`).
- **State Management**:
  - `AuthContext`: Centralized JWT authentication, session tokens, user identities, and role caching.
  - `NotificationContext`: Real-time interval polling and local state synchronization for unread alerts.
- **Data Visualizations**: `recharts` for interactive dimensional radar charts, historical performance line trajectories, and departmental comparison bar charts.
- **HTTP Client**: Axios with request interceptors for automatic JWT authorization headers and response interceptors for 401 session expiration handling.

### 2.2 Flask Backend API
- **Design Pattern**: Application factory pattern (`create_app`) with decoupled modular blueprints:
  - `auth_bp`: Registration, JWT issuance, password verification via bcrypt.
  - `faculty_bp`: Profile management, bio, experience, consolidated dashboard metrics.
  - `performance_bp`: Normalization, category score calculations, weighted overall calculation, historical snapshot storage.
  - `skills_bp`: Categorized skill proficiency tracking, slider updates, diagnostic gap detection.
  - `capacity_bp`: Course catalog browsing, active enrollments, progress tracking, external workshop/FDP certification logging.
  - `recommendations_bp`: AI course suggestions with transparent explainable rationales.
  - `goals_bp`: Short-term, semester, and annual professional development milestones.
  - `achievements_bp`: Gamification center, earned badges, point ledger, and privacy-governed public leaderboard.
  - `notifications_bp`: Event-driven notification retrieval and status updates.
  - `admin_bp`: Institutional analytics, faculty directory search/filter, departmental comparative audits, configurable performance weights.
  - `superadmin_bp`: User lifecycle management, administrator provisioning, system audit logs.
  - `reports_bp`: Downloadable CSV and printable performance portfolio summaries.
  - `ml_bp`: Scikit-learn predictive model inference and comparative evaluation metrics.

### 2.3 Real AI/ML & Analytics Pipeline
- Feature extraction vectorizes faculty metrics:
  $$\vec{X} = [\text{teaching}, \text{research}, \text{training}, \text{activity}, \text{avg\_skill}, \text{experience}, \text{training\_hours}, \text{research\_outputs}, \text{feedback}]$$
- Trained Scikit-learn multi-class classifiers (**Random Forest**, **Decision Tree**, **Logistic Regression**) compare holdout test performance across Accuracy, Precision, Recall, and F1-Score.
- Identifies optimal professional development clusters (e.g., *Research & Publication Acceleration*, *Pedagogical & Student Engagement Focus*, *Advanced Industry & Tech Upskilling*).

### 2.4 Skill Gap Detection & Recommendation Engine
- Compares faculty proficiencies against baseline competency thresholds ($<60/100$).
- Prioritizes deficits into **HIGH**, **MEDIUM**, and **LOW** priority based on:
  - Skill level deficit distance
  - Strategic importance of high-demand domains (AI, ML, Cloud, Cyber Security, Research)
  - Faculty declared development goals
  - Performance weaknesses identified in current semester assessments
- Recommends course offerings directly addressing skill gaps, while deduplicating already completed coursework.
- Formulates transparent, natural-language explanation rationales for each recommendation.

### 2.5 Gamification & Motivation Engine
- Evaluates triggers across training completions, research publications, goal achievements, and score milestones.
- Automatically unlocks system badges (`FIRST_TRAINING`, `CONTINUOUS_LEARNER`, `COURSE_COMPLETION_MASTER`, `RESEARCH_CONTRIBUTOR`, `RESEARCH_MILESTONE`, `EXCELLENT_TEACHER`, `PERFORMANCE_CHAMPION`, `GOAL_ACHIEVER`, `SKILL_IMPROVER`).
- Awards points according to configurable reward rules and updates faculty total points tally.
- Generates competitive faculty leaderboards with an administrator privacy switch.
