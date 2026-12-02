"""
Faculty Upgradation Platform - PRJ_131
Machine Learning Benchmark Synthetic Dataset Generator

NOTE / TRANSPARENCY DISCLAIMER:
This module generates clearly labeled synthetic faculty performance data for training
and evaluating machine learning models. As required by project ethical guidelines,
this synthetic data is for academic demonstration and benchmark purposes and is NOT
represented as real private university faculty data.
"""

import numpy as np
import pandas as pd
from backend.ml.preprocessing import FEATURE_COLUMNS, DEVELOPMENT_NEED_CATEGORIES

def generate_synthetic_dataset(num_samples: int = 1200, random_state: int = 42) -> pd.DataFrame:
    np.random.seed(random_state)
    
    # 1. Experience years: gamma distribution (mean ~ 7 years, range 0 - 30)
    experience = np.clip(np.random.gamma(shape=2.5, scale=3.0, size=num_samples), 0.5, 32.0)

    # 2. Teaching score: normal distribution centered around 72
    teaching_score = np.clip(np.random.normal(loc=72, scale=14, size=num_samples), 20, 99)

    # 3. Research score: correlated slightly with experience, but higher variance
    research_noise = np.random.normal(loc=0, scale=15, size=num_samples)
    research_score = np.clip(35 + (experience * 1.5) + research_noise, 10, 98)

    # 4. Training score: normal distribution centered around 65
    training_score = np.clip(np.random.normal(loc=65, scale=18, size=num_samples), 15, 100)

    # 5. Activity score: normal distribution centered around 68
    activity_score = np.clip(np.random.normal(loc=68, scale=16, size=num_samples), 15, 100)

    # 6. Average skill level: correlated with teaching and research
    avg_skill = np.clip((teaching_score * 0.4 + research_score * 0.4 + np.random.normal(0, 8, num_samples)), 25, 98)

    # 7. Training hours completed: exponential / log-normal
    training_hours = np.clip(np.random.exponential(scale=25, size=num_samples) + (training_score * 0.2), 0, 120)

    # 8. Research outputs count: Poisson-like distribution
    research_outputs = np.clip(np.random.poisson(lam=np.maximum(1, (research_score / 15.0))), 0, 35)

    # 9. Student feedback: tightly correlated with teaching score
    student_feedback = np.clip(teaching_score + np.random.normal(0, 6, num_samples), 30, 100)

    # Determine ground-truth developmental cluster based on objective capability vectors
    targets = []
    for i in range(num_samples):
        t = teaching_score[i]
        r = research_score[i]
        tr = training_score[i]
        sk = avg_skill[i]
        
        overall = (t * 0.4) + (r * 0.3) + (tr * 0.2) + (activity_score[i] * 0.1)

        if overall >= 82 and r >= 75 and t >= 80:
            targets.append('High Performer - Mentorship & Leadership')
        elif r < 50 and (t >= 65 or sk >= 60):
            targets.append('Research & Publication Acceleration')
        elif t < 60 and r >= 50:
            targets.append('Pedagogical & Student Engagement Focus')
        elif sk < 55 or tr < 50:
            targets.append('Advanced Industry & Tech Upskilling')
        else:
            targets.append('Comprehensive Upgradation Required')

    df = pd.DataFrame({
        'teaching_score': np.round(teaching_score, 2),
        'research_score': np.round(research_score, 2),
        'training_score': np.round(training_score, 2),
        'activity_score': np.round(activity_score, 2),
        'avg_skill_level': np.round(avg_skill, 2),
        'experience_years': np.round(experience, 1),
        'training_hours': np.round(training_hours, 1),
        'research_outputs': research_outputs,
        'student_feedback': np.round(student_feedback, 2),
        'development_need': targets,
        'is_synthetic': True
    })

    return df

if __name__ == '__main__':
    df = generate_synthetic_dataset(1200)
    print(f"Generated {len(df)} synthetic benchmark records.")
    print("Class distribution:\n", df['development_need'].value_counts())
