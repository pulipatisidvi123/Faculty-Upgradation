# REST API Documentation - PRJ_131

All endpoints are served under `/api` and return standardized JSON responses. Protected endpoints require the `Authorization: Bearer <JWT_ACCESS_TOKEN>` header.

---

## 1. Authentication (`/api/auth`)

### `POST /api/auth/register`
Registers a new faculty member.
- **Request Body**:
  ```json
  {
    "name": "Dr. Ananya Sharma",
    "email": "ananya@university.edu",
    "password": "Password@123",
    "department_id": 1,
    "designation": "Assistant Professor",
    "qualification": "Ph.D. in Computer Science",
    "experience": 4.0
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "message": "Registration successful",
    "access_token": "eyJhbGciOi...",
    "user": { "id": 4, "email": "ananya@university.edu", "role": "FACULTY" },
    "faculty": { "faculty_id": "FAC123456", "name": "Dr. Ananya Sharma" }
  }
  ```

### `POST /api/auth/login`
Authenticates user and returns JWT token.
- **Request Body**:
  ```json
  {
    "email": "faculty1@university.edu",
    "password": "Faculty@123"
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "access_token": "eyJhbGciOi...",
    "user": { "id": 4, "name": "Dr. Ananya Sharma", "role": "FACULTY" },
    "faculty": { "faculty_id": "FAC2024001", "total_points": 150 }
  }
  ```

### `GET /api/auth/me`
Retrieves currently authenticated session profile.

---

## 2. Faculty Profile & Dashboard (`/api/faculty`)

### `GET /api/faculty/profile`
Returns faculty profile, qualifications, department, and earned rewards.

### `PUT /api/faculty/profile`
Updates designation, qualifications, experience, research interests, and bio.

### `GET /api/faculty/dashboard`
Returns consolidated dashboard metrics: latest assessment scores, historical trend, detected skill gaps, top recommendations, active goals progress, and badge achievements.

---

## 3. Performance Assessment (`/api/performance`)

### `GET /api/performance`
Returns current semester assessment and active formula weights.

### `POST /api/performance`
Submits teaching, research, and activity metrics. Runs the weighted calculation formula, updates historical trajectory, awards improvement points if growth $\ge 5\%$, and updates recommendations.
- **Request Body**:
  ```json
  {
    "academic_year": "2025-2026",
    "semester": "Odd",
    "teaching": {
      "student_feedback": 82.0,
      "attendance": 88.0,
      "courses_handled": 2,
      "teaching_innovation": 75.0,
      "pass_percentage": 86.0,
      "learning_outcomes": 80.0
    },
    "research": {
      "publications": 2,
      "journal_papers": 1,
      "conference_papers": 2,
      "citations": 25,
      "patents": 0,
      "research_projects": 1,
      "books_chapters": 0,
      "grants": 2.5
    },
    "activity": {
      "activity_type": "Department",
      "title": "Lab Curriculum Coordinator",
      "hours_spent": 20.0,
      "score": 85.0
    }
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "message": "Performance assessment calculated and updated successfully",
    "assessment": {
      "overall_score": 75.8,
      "performance_level": "Very Good",
      "teaching_score": 81.2,
      "research_score": 68.0,
      "training_score": 82.0,
      "activity_score": 85.0
    }
  }
  ```

### `GET /api/performance/history`
Returns longitudinal assessment records and comparative statistics between Current, Previous, and Average.

---

## 4. Skills & Diagnostics (`/api/skills`)

### `GET /api/skills`
Returns full skill repository organized by 12 domains.

### `GET /api/skills/my-skills`
Returns current faculty member's skills and proficiency levels ($0-100$).

### `POST /api/skills/my-skills`
Adds or updates a skill proficiency level. Automatically triggers badge check and recommendation refresh.

### `GET /api/skills/gaps`
Identifies and prioritizes skill deficits below intermediate competency benchmark ($<60/100$) categorized as `HIGH PRIORITY`, `MEDIUM PRIORITY`, or `LOW PRIORITY`.

---

## 5. Capacity Building & Training (`/api`)

### `GET /api/courses`
Lists verified course repository with filters for `category`, `level`, and keyword `search`.

### `GET /api/training/my-training`
Returns faculty's enrolled and completed training records.

### `POST /api/training/enroll`
Enrolls in course by `course_id`.

### `PUT /api/training/progress`
Updates course completion status and score. Upon completion, credits motivation points ($+50$ to $+100$) and automatically increments targeted skill levels.

### `POST /api/training/record-external`
Records external FDPs, workshops, or certifications.

---

## 6. AI Recommendations (`/api/recommendations`)

### `GET /api/recommendations`
Returns personalized courses with transparent explainability rationales matching identified skill gaps and goals.

### `POST /api/recommendations/:id/accept`
Accepts a recommendation and automatically enrolls the faculty member in the course.

### `POST /api/recommendations/refresh`
Forces recalculation of recommendation engine.

---

## 7. Goals & Gamification (`/api/goals`, `/api/badges`, `/api/rewards`)

### `GET /api/goals` & `POST /api/goals`
Manages professional milestones. Setting progress to $100\%$ awards $+75$ points and checks for `GOAL_ACHIEVER` badge.

### `GET /api/badges`
Returns list of badges, icons, criteria, and whether earned by the faculty member.

### `GET /api/rewards`
Returns point balance, ledger of rewarded actions, and active earning rules.

### `GET /api/leaderboard`
Returns ranked faculty standings based on points and achievements (governed by admin toggle).

---

## 8. Administrative Analytics & Governance (`/api/admin`)

### `GET /api/admin/faculty`
Searchable and filterable directory of all university faculty members.

### `GET /api/admin/faculty/:id`
Deep-dive audit view for a specific faculty member.

### `GET /api/admin/statistics`
Institutional KPIs: university average scores, performance distributions, training completion rate, common skill deficits, and top performers.

### `GET /api/admin/departments`
Department-wise comparison metrics across Teaching, Research, Training, and Activities.

### `PUT /api/admin/settings/weights`
Configures performance formula weights (ensuring they sum to $1.00$).

### `PUT /api/admin/settings/leaderboard`
Enables or disables public faculty leaderboard visibility.

### `GET /api/admin/audit-logs`
Returns security and operational audit event history.

---

## 9. Machine Learning Pipeline (`/api/ml`)

### `POST /api/ml/predict`
Runs real-time inference on a feature dictionary, returning predicted development category, confidence score, and feature importances.

### `GET /api/ml/faculty/:id`
Runs ML inference on a live faculty member's profile.

### `GET /api/ml/evaluation`
Returns cross-validation and holdout validation metrics comparing Random Forest, Decision Tree, and Logistic Regression models.
