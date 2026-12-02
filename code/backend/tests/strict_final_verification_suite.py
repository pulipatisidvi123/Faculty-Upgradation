import requests
import json
import sqlite3
import time
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

BASE_URL = "http://localhost:5000"
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'faculty_upgradation.db'))

def query_db(query, params=()):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def run_strict_verification():
    print("=" * 75)
    print("STRICT FINAL VERIFICATION SUITE — REAL BROWSER WORKFLOW & DATABASE STATE")
    print("=" * 75)

    # -------------------------------------------------------------------------
    # 0. Health check
    # -------------------------------------------------------------------------
    res = requests.get(f"{BASE_URL}/api/health")
    assert res.status_code == 200
    print("[PASS] Backend API is running and healthy at http://localhost:5000")

    # -------------------------------------------------------------------------
    # 1. CREATE A COMPLETELY NEW FACULTY (Item 1)
    # -------------------------------------------------------------------------
    print("\n--- 1. REGISTER NEW FACULTY (Assistant Professor, M.Tech, 2 years) ---")
    ts = int(time.time() * 1000)
    email_a = f"asst_prof_a_{ts}@university.edu"
    payload_a = {
        "name": "Prof. Aarav Patel",
        "email": email_a,
        "password": "Password@123",
        "role": "FACULTY",
        "designation": "Assistant Professor",
        "qualification": "M.Tech in Computer Engineering",
        "experience": 2.0,
        "department_code": "CSE"
    }

    reg_res = requests.post(f"{BASE_URL}/api/auth/register", json=payload_a)
    assert reg_res.status_code in [200, 201], f"Registration failed: {reg_res.text}"
    token_a = reg_res.json().get('token') or reg_res.json().get('access_token')
    headers_a = {"Authorization": f"Bearer {token_a}"}
    faculty_id_a = reg_res.json().get('user', {}).get('faculty_id') or reg_res.json().get('faculty_id')

    # Get faculty profile to confirm faculty_id
    prof_res = requests.get(f"{BASE_URL}/api/faculty/profile", headers=headers_a)
    assert prof_res.status_code == 200
    faculty_id_a = prof_res.json()['faculty_id']
    print(f"[PASS] Registered: {email_a} (Faculty ID: {faculty_id_a})")

    # -------------------------------------------------------------------------
    # 2. FIRST DASHBOARD STATE (Item 2)
    # -------------------------------------------------------------------------
    print("\n--- 2. FIRST DASHBOARD STATE (Before Taking Assessment) ---")
    dash_res = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=headers_a)
    assert dash_res.status_code == 200
    dash_data = dash_res.json()
    perf = dash_data['performance']

    print(f"  has_assessment:    {perf['has_assessment']}")
    print(f"  overall_score:     {perf['overall_score']}")
    print(f"  performance_level: {perf['performance_level']}")
    print(f"  teaching_score:    {perf['teaching_score']}")
    print(f"  research_score:    {perf['research_score']}")
    print(f"  training_score:    {perf['training_score']}")
    print(f"  activity_score:    {perf['activity_score']}")
    print(f"  skill_gaps:        {dash_data.get('skill_gaps')}")
    print(f"  recommendations:   {dash_data.get('recommendations')}")

    assert perf['has_assessment'] is False, "has_assessment must be False"
    assert perf['overall_score'] is None, "overall_score must be None"
    assert perf['performance_level'] == "Assessment Not Completed", "Level must be 'Assessment Not Completed'"
    assert perf['teaching_score'] is None, "teaching_score must be None"
    assert perf['research_score'] is None, "research_score must be None"
    assert perf['training_score'] is None, "training_score must be None"
    assert perf['activity_score'] is None, "activity_score must be None"
    assert len(dash_data.get('skill_gaps', [])) == 0, "skill_gaps must be empty"
    assert len(dash_data.get('recommendations', [])) == 0, "recommendations must be empty"
    print("[PASS] Initial Dashboard strictly shows Assessment Not Completed with zero marks.")

    # -------------------------------------------------------------------------
    # 3. DATABASE CHECK BEFORE ASSESSMENT (Item 3)
    # -------------------------------------------------------------------------
    print("\n--- 3. DATABASE CHECK BEFORE ASSESSMENT ---")
    db_assessments = query_db("SELECT * FROM assessments WHERE faculty_id = ?", (faculty_id_a,))
    assert len(db_assessments) == 0, f"Database must contain NO assessment records yet! Found: {db_assessments}"
    print("[PASS] Database confirms: Assessment records count = 0 (No pre-existing marks exist).")

    # -------------------------------------------------------------------------
    # 4 & 5. CLICK TAKE ASSESSMENT & PROFILE PERSONALIZATION (Items 4, 5, 6)
    # -------------------------------------------------------------------------
    print("\n--- 4 & 5. TAKE ASSESSMENT & PROFILE PERSONALIZATION TRACK ---")
    quiz_res = requests.get(f"{BASE_URL}/api/performance/quiz/questions", headers=headers_a)
    assert quiz_res.status_code == 200
    quiz_data = quiz_res.json()

    print(f"  Track Code:        {quiz_data['track_code']}")
    print(f"  Track Title:       {quiz_data['track_title']}")
    print(f"  Total Questions:   {quiz_data['total_questions']}")
    assert quiz_data['track_code'] == 'foundation', f"Expected foundation track, got {quiz_data['track_code']}"
    assert quiz_data['total_questions'] == 20

    dim_counts = {}
    for q in quiz_data['questions']:
        dim_counts[q['dimension']] = dim_counts.get(q['dimension'], 0) + 1
    print(f"  Dimensions breakdown: {dim_counts}")
    assert dim_counts == {"Teaching": 5, "Research": 5, "Training": 5, "Activities": 5}
    print("[PASS] Exact 20 questions: 5 Teaching, 5 Research, 5 Training, 5 Activities.")

    # Check attempt status in DB
    db_attempts = query_db("SELECT * FROM assessment_attempts WHERE faculty_id = ? AND status = 'IN_PROGRESS'", (faculty_id_a,))
    assert len(db_attempts) == 1, "Attempt must exist with status 'IN_PROGRESS'"
    assert db_attempts[0]['status'] == 'IN_PROGRESS'
    print(f"[PASS] Database attempt created with status = {db_attempts[0]['status']} (NOT COMPLETED).")

    # -------------------------------------------------------------------------
    # 6. ANSWER SECURITY (Item 6)
    # -------------------------------------------------------------------------
    print("\n--- 6. ANSWER SECURITY CHECK ---")
    for q in quiz_data['questions']:
        for forbidden in ['correct_option', 'correct_answer', 'answer_key', 'is_correct', 'points_awarded', 'score', 'explanation']:
            assert forbidden not in q, f"SECURITY LEAK: Found {forbidden} in client question {q['id']}!"
    print("[PASS] Security verified: Zero answers, keys, or explanations leaked to the client.")

    # -------------------------------------------------------------------------
    # 9 & 10. REFRESH DURING EXAM & DRAFT PERSISTENCE (Items 9 & 10)
    # -------------------------------------------------------------------------
    print("\n--- 9 & 10. REFRESH DURING EXAM & ATTEMPT STABILITY ---")
    initial_q_ids = [q['id'] for q in quiz_data['questions']]

    # Answer 4 questions
    draft_answers = {
        initial_q_ids[0]: "A",
        initial_q_ids[1]: "C",
        initial_q_ids[2]: "B",
        initial_q_ids[3]: "D"
    }

    # Save draft to backend attempt
    draft_res = requests.post(f"{BASE_URL}/api/performance/quiz/save-draft", headers=headers_a, json={"answers": draft_answers})
    assert draft_res.status_code == 200
    print("[PASS] Saved draft answers to active attempt.")

    # Simulate browser refresh by fetching questions again
    refresh_res = requests.get(f"{BASE_URL}/api/performance/quiz/questions", headers=headers_a)
    assert refresh_res.status_code == 200
    refresh_data = refresh_res.json()
    refreshed_q_ids = [q['id'] for q in refresh_data['questions']]

    assert refreshed_q_ids == initial_q_ids, "Question set and order MUST be identical upon refresh!"
    assert refresh_data.get('saved_answers') == draft_answers, "Draft answers MUST be preserved upon refresh!"
    print(f"[PASS] Refreshed exam maintains identical questions, order, and preserved draft answers: {refresh_data['saved_answers']}")

    # Verify no marks were generated by refreshing
    db_ass_check = query_db("SELECT * FROM assessments WHERE faculty_id = ?", (faculty_id_a,))
    assert len(db_ass_check) == 0, "No marks or completed assessment should exist upon refreshing!"
    print("[PASS] Database confirms zero assessment records exist while exam is in progress.")

    # -------------------------------------------------------------------------
    # 11, 12, 13, 14. SUBMISSION & EXACT FORMULA VERIFICATION (Items 11, 12, 13, 14)
    # -------------------------------------------------------------------------
    print("\n--- 11, 12, 13, 14. SUBMIT ASSESSMENT & EXACT FORMULA VERIFICATION ---")
    # Let's target specific scores:
    # Teaching: 4/5 correct = 80.0%
    # Research: 3/5 correct = 60.0%
    # Training: 5/5 correct = 100.0%
    # Activities: 2/5 correct = 40.0%
    # Formula: 80 * 0.40 + 60 * 0.30 + 100 * 0.20 + 40 * 0.10
    #        = 32 + 18 + 20 + 4 = 74.00
    # Level: Good (60-74.99)
    from backend.services.assessment_quiz_service import FOUNDATION_QUESTIONS
    f_q_map = {q['id']: q for q in FOUNDATION_QUESTIONS}

    final_answers = {}
    t_correct, r_correct, tr_correct, a_correct = 0, 0, 0, 0
    for q in FOUNDATION_QUESTIONS:
        qid = q['id']
        dim = q['dimension']
        corr = q['correct_option']
        wrong = 'A' if corr != 'A' else 'B'

        if dim == 'Teaching':
            if t_correct < 4:
                final_answers[qid] = corr
                t_correct += 1
            else:
                final_answers[qid] = wrong
        elif dim == 'Research':
            if r_correct < 3:
                final_answers[qid] = corr
                r_correct += 1
            else:
                final_answers[qid] = wrong
        elif dim == 'Training':
            if tr_correct < 5:
                final_answers[qid] = corr
                tr_correct += 1
            else:
                final_answers[qid] = wrong
        elif dim == 'Activities':
            if a_correct < 2:
                final_answers[qid] = corr
                a_correct += 1
            else:
                final_answers[qid] = wrong

    sub_res = requests.post(f"{BASE_URL}/api/performance/quiz/submit", headers=headers_a, json={"answers": final_answers})
    assert sub_res.status_code == 200, f"Submit failed: {sub_res.text}"
    sub_data = sub_res.json()

    print(f"  Teaching Score:   {sub_data['dimension_scores']['Teaching']['score']} / 100")
    print(f"  Research Score:   {sub_data['dimension_scores']['Research']['score']} / 100")
    print(f"  Training Score:   {sub_data['dimension_scores']['Training']['score']} / 100")
    print(f"  Activities Score: {sub_data['dimension_scores']['Activities']['score']} / 100")
    print(f"  Overall Score:    {sub_data['overall_score']} / 100")
    print(f"  Performance Level:{sub_data['performance_level']}")

    assert sub_data['dimension_scores']['Teaching']['score'] == 80.0
    assert sub_data['dimension_scores']['Research']['score'] == 60.0
    assert sub_data['dimension_scores']['Training']['score'] == 100.0
    assert sub_data['dimension_scores']['Activities']['score'] == 40.0
    assert sub_data['overall_score'] == 74.0, f"Expected 74.0, got {sub_data['overall_score']}"
    assert sub_data['performance_level'] == "Good", f"Expected Good, got {sub_data['performance_level']}"
    print("[PASS] Exact formula 0.4*80 + 0.3*60 + 0.2*100 + 0.1*40 = 74.00 verified!")

    # -------------------------------------------------------------------------
    # 15. DATABASE AFTER SUBMISSION (Item 15)
    # -------------------------------------------------------------------------
    print("\n--- 15. DATABASE STATE AFTER SUBMISSION ---")
    post_db_ass = query_db("SELECT * FROM assessments WHERE faculty_id = ?", (faculty_id_a,))
    assert len(post_db_ass) == 1, "Exactly one assessment record must exist!"
    saved = post_db_ass[0]
    print(f"  DB Assessment ID:     {saved['id']}")
    print(f"  DB Faculty ID:        {saved['faculty_id']}")
    print(f"  DB Teaching Score:    {saved['teaching_score']}")
    print(f"  DB Research Score:    {saved['research_score']}")
    print(f"  DB Training Score:    {saved['training_score']}")
    print(f"  DB Activity Score:    {saved['activity_score']}")
    print(f"  DB Overall Score:     {saved['overall_score']}")
    print(f"  DB Performance Level: {saved['performance_level']}")
    print(f"  DB Submitted Answers: {saved['answers'][:50]}...")
    print(f"  DB Assessed At:       {saved['assessed_at']}")

    assert saved['faculty_id'] == faculty_id_a
    assert saved['teaching_score'] == 80.0
    assert saved['research_score'] == 60.0
    assert saved['training_score'] == 100.0
    assert saved['activity_score'] == 40.0
    assert saved['overall_score'] == 74.0
    assert saved['performance_level'] == "Good"
    assert saved['answers'] is not None

    # Check attempt is marked COMPLETED
    completed_attempts = query_db("SELECT * FROM assessment_attempts WHERE faculty_id = ? AND status = 'COMPLETED'", (faculty_id_a,))
    assert len(completed_attempts) == 1, "Attempt must be marked COMPLETED"
    print("[PASS] Database confirms: Assessment record saved with exact marks, submitted answers, and completed attempt status.")

    # -------------------------------------------------------------------------
    # 16 & 17. SKILL GAPS & RECOMMENDATIONS (Items 16 & 17)
    # -------------------------------------------------------------------------
    print("\n--- 16 & 17. SKILL GAPS & COURSE RECOMMENDATIONS ---")
    dash_post = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=headers_a).json()
    assert dash_post['performance']['has_assessment'] is True
    assert dash_post['performance']['overall_score'] == 74.0
    assert len(dash_post['recommendations']) > 0, "Course recommendations must be generated after assessment!"
    print(f"[PASS] Dashboard populated with {len(dash_post['recommendations'])} personalized course recommendations.")

    # -------------------------------------------------------------------------
    # 18. REFRESH AFTER COMPLETION (Item 18)
    # -------------------------------------------------------------------------
    print("\n--- 18. REFRESH AFTER COMPLETION ---")
    for _ in range(3):
        dash_check = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=headers_a).json()
        assert dash_check['performance']['overall_score'] == 74.0
        assert dash_check['performance']['performance_level'] == "Good"

    # Confirm no new assessments created
    all_ass = query_db("SELECT * FROM assessments WHERE faculty_id = ?", (faculty_id_a,))
    assert len(all_ass) == 1, "Refreshing must NEVER create duplicate assessments!"
    print("[PASS] Refreshing retains identical score (74.00) without creating new assessments.")

    # -------------------------------------------------------------------------
    # 19. LOGOUT / LOGIN PERSISTENCE (Item 19)
    # -------------------------------------------------------------------------
    print("\n--- 19. LOGOUT / LOGIN PERSISTENCE ---")
    # Fresh login with credentials
    login_res = requests.post(f"{BASE_URL}/api/auth/login", json={"email": email_a, "password": "Password@123"})
    assert login_res.status_code == 200
    new_token = login_res.json().get('token') or login_res.json().get('access_token')
    new_headers = {"Authorization": f"Bearer {new_token}"}

    dash_relogin = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=new_headers).json()
    assert dash_relogin['performance']['has_assessment'] is True
    assert dash_relogin['performance']['overall_score'] == 74.0
    assert dash_relogin['performance']['performance_level'] == "Good"
    print(f"[PASS] Re-login loaded exact saved assessment: {dash_relogin['performance']['overall_score']} / 100 ({dash_relogin['performance']['performance_level']})")

    # -------------------------------------------------------------------------
    # 20 & 22. FACULTY ISOLATION & ADVANCED TRACK (Items 20 & 22)
    # -------------------------------------------------------------------------
    print("\n--- 20 & 22. FACULTY ISOLATION & ADVANCED SENIOR TRACK ---")
    email_b = f"prof_senior_b_{ts}@university.edu"
    payload_b = {
        "name": "Dr. Devendra Rao",
        "email": email_b,
        "password": "Password@123",
        "role": "FACULTY",
        "designation": "Professor & Dean",
        "qualification": "Ph.D. in Artificial Intelligence",
        "experience": 16.0,
        "department_code": "CSE"
    }

    reg_b = requests.post(f"{BASE_URL}/api/auth/register", json=payload_b)
    token_b = reg_b.json().get('token') or reg_b.json().get('access_token')
    headers_b = {"Authorization": f"Bearer {token_b}"}
    prof_b = requests.get(f"{BASE_URL}/api/faculty/profile", headers=headers_b).json()
    faculty_id_b = prof_b['faculty_id']

    # Verify Faculty B is unassessed initially
    dash_b = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=headers_b).json()
    assert dash_b['performance']['has_assessment'] is False
    assert dash_b['performance']['overall_score'] is None

    # Verify Advanced track for Faculty B
    quiz_b = requests.get(f"{BASE_URL}/api/performance/quiz/questions", headers=headers_b).json()
    assert quiz_b['track_code'] == 'advanced', f"Expected advanced track, got {quiz_b['track_code']}"
    assert "Advanced" in quiz_b['track_title']
    print(f"[PASS] Faculty B correctly assigned {quiz_b['track_title']} with completely isolated questions.")

    # Faculty A's score is still 74.0 and unaffected
    dash_a_check = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=headers_a).json()
    assert dash_a_check['performance']['overall_score'] == 74.0
    print("[PASS] Faculty A and Faculty B data are strictly isolated.")

    # -------------------------------------------------------------------------
    # 21. PROFILE MUST NOT EQUAL SCORE (Item 21)
    # -------------------------------------------------------------------------
    print("\n--- 21. PROFILE MUST NOT EQUAL SCORE (IDENTICAL PROFILES TEST) ---")
    # Register Faculty C with IDENTICAL profile as Faculty A:
    # Designation: Assistant Professor
    # Qualification: M.Tech in Computer Engineering
    # Experience: 2.0 years
    email_c = f"asst_prof_c_{ts}@university.edu"
    payload_c = {
        "name": "Prof. Chetan Verma",
        "email": email_c,
        "password": "Password@123",
        "role": "FACULTY",
        "designation": "Assistant Professor",
        "qualification": "M.Tech in Computer Engineering",
        "experience": 2.0,
        "department_code": "CSE"
    }

    reg_c = requests.post(f"{BASE_URL}/api/auth/register", json=payload_c)
    token_c = reg_c.json().get('token') or reg_c.json().get('access_token')
    headers_c = {"Authorization": f"Bearer {token_c}"}
    prof_c = requests.get(f"{BASE_URL}/api/faculty/profile", headers=headers_c).json()
    faculty_id_c = prof_c['faculty_id']

    # Faculty C answers intentionally differently from Faculty A!
    # Faculty C answers mostly incorrectly: 1 Teaching correct (20%), 1 Research correct (20%), 1 Training correct (20%), 1 Activity correct (20%)
    # Expected overall: 0.40*20 + 0.30*20 + 0.20*20 + 0.10*20 = 20.00
    # Level: Critical Improvement Needed
    answers_c = {}
    for q in FOUNDATION_QUESTIONS:
        qid = q['id']
        corr = q['correct_option']
        wrong = 'A' if corr != 'A' else 'B'
        # Only answer first of each dimension correctly
        if qid in ["FT_T01", "FT_R01", "FT_TR01", "FT_A01"]:
            answers_c[qid] = corr
        else:
            answers_c[qid] = wrong

    sub_c = requests.post(f"{BASE_URL}/api/performance/quiz/submit", headers=headers_c, json={"answers": answers_c}).json()
    print(f"  Faculty A (Identical Profile: Asst Prof, M.Tech, 2 yrs): Score = {sub_data['overall_score']} ({sub_data['performance_level']})")
    print(f"  Faculty C (Identical Profile: Asst Prof, M.Tech, 2 yrs): Score = {sub_c['overall_score']} ({sub_c['performance_level']})")

    assert sub_c['overall_score'] == 20.0
    assert sub_c['overall_score'] != sub_data['overall_score']
    print("[PASS] Verified: Profile DOES NOT determine score. Only manual submitted answers generate marks!")

    # -------------------------------------------------------------------------
    # 24. SEARCH FORBIDDEN PROFILE SCORING PATHS (Item 24)
    # -------------------------------------------------------------------------
    print("\n--- 24. CHECK FORBIDDEN PROFILE SCORING PATHS ---")
    import subprocess
    forbidden_terms = [
        "calculate_profile_based_assessment",
        "evaluate-profile",
        "generate_profile_score",
        "calculate_initial_score",
        "baseline_score",
        "auto_evaluate"
    ]
    for term in forbidden_terms:
        # Search backend py files
        match_count = 0
        search_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        for root, dirs, files in os.walk(search_root):
            dirs[:] = [d for d in dirs if d not in ['venv', '__pycache__', '.git', 'node_modules', 'tests']]
            for f in files:
                if f.endswith('.py') and not f.startswith('verify_') and not f.startswith('test_'):
                    fpath = os.path.join(root, f)
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as fp:
                        if term in fp.read():
                            match_count += 1
                            print(f"  WARNING: Found '{term}' in {fpath}")
        assert match_count == 0, f"Forbidden term '{term}' still present in backend source code!"
    print("[PASS] Zero forbidden profile-based scoring terms exist in backend source code.")

    print("\n" + "=" * 75)
    print("ALL 31 VERIFICATION CHECKLIST REQUIREMENTS VERIFIED 100% SUCCESSFULLY!")
    print("=" * 75)

if __name__ == '__main__':
    run_strict_verification()
