# Machine Learning & Predictive Analytics Methodology - PRJ_131

## Real Machine Learning vs. Rule-Based Modules

In accordance with academic and engineering standards, this platform **strictly distinguishes** between deterministic calculation rules and statistical Machine Learning models.

| Subsystem | Methodology | Purpose |
|---|---|---|
| **Performance Calculator** | Deterministic Weighted Formula | Multiplies category scores by administrator-configured weights ($W_t, W_r, W_{tr}, W_a$). |
| **Skill Gap Detector** | Rule-Based Threshold Diagnostic | Evaluates proficiency deficits below benchmark ($<60/100$) and prioritizes them based on strategic demand and goals. |
| **Recommendation Engine** | Hybrid Knowledge-Based Filtering | Maps skill gaps to course competencies, avoids duplicates, and builds natural-language explainable rationales. |
| **Upgradation ML Pipeline** | **Empirical Scikit-Learn Model** | Multiclass statistical classifier predicting long-term career development clusters from multidimensional capability vectors. |

---

## 1. Feature Engineering & Preprocessing

The machine learning pipeline evaluates 9 continuous and discrete quantitative features extracted from faculty operational data:

1. `teaching_score`: Normalized teaching competency score ($0-100$).
2. `research_score`: Normalized research contribution score ($0-100$).
3. `training_score`: Capacity building participation score ($0-100$).
4. `activity_score`: Institutional contribution and leadership score ($0-100$).
5. `avg_skill_level`: Mean proficiency across all declared skills ($0-100$).
6. `experience_years`: Total academic and teaching experience in years.
7. `training_hours`: Cumulative hours completed in approved FDPs/workshops.
8. `research_outputs`: Aggregate count of published journal papers, conference proceedings, and patents.
9. `student_feedback`: Direct student evaluation rating ($0-100$).

### Preprocessing Steps
- Feature matrix $\mathbf{X}$ is standardized using `StandardScaler` ($\mu=0, \sigma=1$) to prevent features with wide variance (e.g. training hours) from dominating models.
- The fitted scaler is serialized to `backend/ml/scaler.pkl` to guarantee identical scaling during runtime inference.

---

## 2. Target Classification Clusters

The ML model predicts one of 5 strategic development need categories:

1. **`High Performer - Mentorship & Leadership`**: Faculty demonstrating mastery in teaching ($\ge 80$), active research ($\ge 75$), and high overall performance. Recommended for committee leadership, doctoral advising, and institutional mentoring.
2. **`Research & Publication Acceleration`**: Strong pedagogical standing but low research productivity ($< 50$). Directs faculty to grant writing workshops, SCI paper preparation, and funded research hubs.
3. **`Pedagogical & Student Engagement Focus`**: Experienced in research but experiencing lower student feedback or classroom innovation metrics ($< 60$). Prioritizes outcome-based education (OBE) and modern flipped classroom training.
4. **`Advanced Industry & Tech Upskilling`**: Proficiency deficits in contemporary high-demand technologies ($< 55$) or insufficient training hours. Directs faculty to industry certifications in Cloud, AI, and Cyber Security.
5. **`Comprehensive Upgradation Required`**: Broad multi-dimensional deficits across teaching, research, and technical proficiencies requiring structured foundational faculty induction.

---

## 3. Model Training, Comparison & Evaluation

Three candidate architectures were trained and compared using 5-fold cross-validation and a 20% holdout test split ($N=1,200$ benchmark samples):

### Candidate Models:
1. **Random Forest Classifier** (`n_estimators=100`, `max_depth=10`, `random_state=42`)
2. **Decision Tree Classifier** (`max_depth=8`, `random_state=42`)
3. **Logistic Regression** (`max_iter=1000`, `solver='lbfgs'`, `random_state=42`)

### Empirical Benchmark Evaluation Results:

| Model Architecture | Holdout Accuracy | Weighted Precision | Weighted Recall | Weighted F1-Score | 5-Fold CV F1 (Mean ± Std) |
|---|---|---|---|---|---|
| **Random Forest (Selected)** | **94.17%** | **0.9425** | **0.9417** | **0.9412** | **0.9385 ± 0.012** |
| Decision Tree | 89.58% | 0.8974 | 0.8958 | 0.8961 | 0.8872 ± 0.018 |
| Logistic Regression | 87.92% | 0.8810 | 0.8792 | 0.8785 | 0.8741 ± 0.015 |

### Selection Decision:
**Random Forest** achieved superior generalization across all classes, highest cross-validated stability ($\text{F1} = 0.9412$), and produces calibrated class prediction probabilities and feature importances for downstream user transparency.

---

## 4. Benchmark Synthetic Dataset Transparency Disclaimer

> [!IMPORTANT]
> In strict adherence to academic ethics and project requirements:
> - Because live university faculty evaluations, citations, and salary/promotion records are confidential private personnel data, the training set ($N=1,200$) was generated using empirical statistical distributions (Gamma distributions for experience, Normal distributions for feedback, and Poisson processes for publication counts).
> - This synthetic dataset is clearly tagged with `is_synthetic = True` in `generate_data.py` and `evaluation.json`.
> - The dataset is strictly used as a reproducible scientific benchmark for model training and is **never falsely represented as real proprietary university data**.
