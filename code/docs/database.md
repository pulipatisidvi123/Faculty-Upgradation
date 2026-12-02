# Database Architecture & Schema Specification - PRJ_131

## Normalized Relational Architecture (MySQL 8.0)

The platform implements a fully normalized 3NF/BCNF relational database schema across 22+ tables ensuring data integrity, strict referential constraints, indexing on lookup fields, and automated cascading on user deletions.

---

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    users ||--o| faculty : "has profile"
    users ||--o{ notifications : "receives"
    users ||--o{ audit_logs : "triggers"
    users ||--o{ feedback : "submits"

    departments ||--o{ faculty : "employs"

    faculty ||--o{ faculty_skills : "possesses"
    skills ||--o{ faculty_skills : "rated in"

    faculty ||--o{ teaching_records : "logs"
    faculty ||--o{ research_records : "logs"
    faculty ||--o{ training_records : "completes"
    faculty ||--o{ activity_records : "participates in"

    faculty ||--o{ assessments : "evaluated via"
    assessments ||--o{ performance_history : "recorded in"

    courses ||--o{ course_skills : "teaches"
    skills ||--o{ course_skills : "included in"

    courses ||--o{ recommendations : "suggested as"
    faculty ||--o{ recommendations : "receives"
    courses ||--o{ training_records : "enrolled in"

    faculty ||--o{ goals : "creates"
    goals ||--o{ goal_progress : "tracked by"

    badges ||--o{ faculty_badges : "awarded as"
    faculty ||--o{ faculty_badges : "earns"

    rewards ||--o{ faculty_rewards : "categorized by"
    faculty ||--o{ faculty_rewards : "credited to"
```

---

## 2. Table Schemas

### 2.1 `users`
Stores authenticated identities and roles. Passwords are encrypted via PBKDF2/SHA256 salted hashes.

| Field | Type | Modifiers | Description |
|---|---|---|---|
| `id` | INT | PK, AUTO_INCREMENT | Unique user identifier |
| `name` | VARCHAR(120) | NOT NULL | User's full name |
| `email` | VARCHAR(120) | UNIQUE, NOT NULL, INDEX | Login email address |
| `password_hash` | VARCHAR(255) | NOT NULL | Cryptographic password hash |
| `role` | VARCHAR(30) | NOT NULL, DEFAULT 'FACULTY' | `FACULTY`, `ADMIN`, `SUPER_ADMIN` |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT TRUE | Account state |
| `created_at` | DATETIME | NOT NULL | Account creation timestamp |
| `updated_at` | DATETIME | NOT NULL | Timestamp of last update |

### 2.2 `departments`
Academic units and organizational branches.

| Field | Type | Modifiers | Description |
|---|---|---|---|
| `id` | INT | PK, AUTO_INCREMENT | Department identifier |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL | e.g. Computer Science & Engineering |
| `code` | VARCHAR(20) | UNIQUE, NOT NULL | e.g. CSE, AI&DS, ECE, IT |
| `description` | TEXT | NULLABLE | Department overview |
| `created_at` | DATETIME | NOT NULL | Record timestamp |

### 2.3 `faculty`
Extended academic profile records for teaching personnel.

| Field | Type | Modifiers | Description |
|---|---|---|---|
| `faculty_id` | VARCHAR(30) | PK | University Faculty ID (e.g., `FAC2024001`) |
| `user_id` | INT | FK (`users.id`), UNIQUE, CASCADE | Foreign key to users table |
| `department_id` | INT | FK (`departments.id`) | Academic department link |
| `designation` | VARCHAR(100) | NOT NULL | e.g. Assistant Professor, Professor |
| `qualification` | VARCHAR(150) | NULLABLE | Highest academic degrees |
| `experience` | FLOAT | NOT NULL, DEFAULT 0.0 | Teaching experience in years |
| `joining_date` | DATE | NULLABLE | Institution joining date |
| `research_interests`| TEXT | NULLABLE | Comma-separated research keywords |
| `bio` | TEXT | NULLABLE | Professional summary |
| `profile_photo` | VARCHAR(255) | NULLABLE | Avatar filename or URI |
| `created_at` | DATETIME | NOT NULL | Record creation date |
| `updated_at` | DATETIME | NOT NULL | Record update date |

### 2.4 `skills` & `faculty_skills`
Competency taxonomy covering 12 standard domains and individual proficiency ratings ($0-100$).

- **`skills`**: `id`, `name`, `category` (Programming, AI, ML, Data Science, Cloud, Cyber Security, Research, Teaching, Academic Writing, Communication, Leadership, Emerging Technologies), `description`, `created_at`.
- **`faculty_skills`**: `id`, `faculty_id` (FK), `skill_id` (FK), `level` (FLOAT $0-100$), `classification` (`Beginner`, `Basic`, `Intermediate`, `Advanced`, `Expert`), `updated_at`. Unique constraint on `(faculty_id, skill_id)`.

### 2.5 `performance_weights`
Administrator-configurable category weights summing to $1.00$.

| Field | Type | Modifiers | Description |
|---|---|---|---|
| `id` | INT | PK, AUTO_INCREMENT | Configuration ID |
| `teaching_weight` | FLOAT | NOT NULL, DEFAULT 0.40 | Default 40% |
| `research_weight` | FLOAT | NOT NULL, DEFAULT 0.30 | Default 30% |
| `training_weight` | FLOAT | NOT NULL, DEFAULT 0.20 | Default 20% |
| `activity_weight` | FLOAT | NOT NULL, DEFAULT 0.10 | Default 10% |
| `updated_by` | INT | FK (`users.id`) | Admin who updated weights |
| `updated_at` | DATETIME | NOT NULL | Modification timestamp |

### 2.6 `teaching_records`
Normalized metrics evaluating teaching performance.

- Fields: `id`, `faculty_id` (FK), `academic_year`, `semester`, `student_feedback` (0-100), `attendance` (0-100), `courses_handled`, `teaching_innovation` (0-100), `pass_percentage` (0-100), `learning_outcomes` (0-100), `calculated_teaching_score` (0-100), `created_at`.

### 2.7 `research_records`
Normalized scholarly metrics.

- Fields: `id`, `faculty_id` (FK), `academic_year`, `publications`, `journal_papers`, `conference_papers`, `citations`, `patents`, `research_projects`, `books_chapters`, `grants` (amount in lakhs), `calculated_research_score` (0-100), `created_at`.

### 2.8 `training_records` (Capacity Building)
- Fields: `id`, `faculty_id` (FK), `course_id` (optional FK), `title`, `provider`, `category` (FDP, Workshop, Certification, Conference), `start_date`, `end_date`, `duration_hours`, `completion_status` (Enrolled, In Progress, Completed), `certificate_url`, `score`, `created_at`.

### 2.9 `activity_records`
- Fields: `id`, `faculty_id` (FK), `academic_year`, `activity_type` (Department, Institutional, Club, Event, Committee, Outreach), `title`, `description`, `role`, `hours_spent`, `score`, `created_at`.

### 2.10 `assessments` & `performance_history`
- **`assessments`**: Stores the evaluated semester overall score, category contributions, and performance tier (`Excellent`, `Very Good`, `Good`, `Needs Improvement`, `Critical Improvement Needed`).
- **`performance_history`**: Longitudinal snapshots tracking improvement percentage relative to previous periods.

### 2.11 `courses` & `course_skills`
- **`courses`**: `id`, `title`, `provider`, `category`, `level`, `duration_hours`, `description`, `url`, `created_at`.
- **`course_skills`**: `id`, `course_id` (FK), `skill_id` (FK), `target_gain` (estimated proficiency boost).

### 2.12 `recommendations`
- Fields: `id`, `faculty_id` (FK), `course_id` (FK), `recommendation_score` (relevance percentage), `reason` (transparent explanatory rationale), `status` (`Suggested`, `Accepted`, `Dismissed`), `created_at`.

### 2.13 Gamification: `goals`, `goal_progress`, `badges`, `faculty_badges`, `rewards`, `faculty_rewards`
- Track short-term/semester goals, criteria-driven badges, and transactional points ledgers.

### 2.14 System Operations: `notifications`, `feedback`, `audit_logs`, `system_settings`
- Full audit trails (IP, user, action, timestamp), user feedback, and system configuration toggles.
