import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_live_flow():
    print("=" * 60)
    print("TESTING LIVE RUNNING APPLICATION API AT http://localhost:5000")
    print("=" * 60)

    # 1. Health check
    res = requests.get(f"{BASE_URL}/api/health")
    assert res.status_code == 200, f"Health check failed: {res.status_code}"
    print("[PASS] Backend API is healthy and reachable.")

    # 2. Register new test faculty
    email = f"test_faculty_{int(time.time())}@university.edu"
    reg_payload = {
        "name": "Dr. Ananya Sharma",
        "email": email,
        "password": "Password@123",
        "role": "FACULTY",
        "designation": "Assistant Professor",
        "qualification": "M.Tech in Artificial Intelligence",
        "experience": 2.0,
        "department_code": "CSE"
    }

    reg_res = requests.post(f"{BASE_URL}/api/auth/register", json=reg_payload)
    assert reg_res.status_code in [200, 201], f"Registration failed: {reg_res.status_code}, {reg_res.text}"
    token = reg_res.json().get('token') or reg_res.json().get('access_token')
    headers = {"Authorization": f"Bearer {token}"}
    print(f"[PASS] Registered new faculty: {email}")

    # 3. Check Dashboard - Must show Assessment Not Completed
    dash_res = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=headers)
    assert dash_res.status_code == 200, f"Dashboard failed: {dash_res.status_code}"
    dash = dash_res.json()
    perf = dash['performance']
    print(f"Dashboard status before test:")
    print(f"  has_assessment:    {perf['has_assessment']}")
    print(f"  overall_score:     {perf['overall_score']}")
    print(f"  performance_level: {perf['performance_level']}")
    assert perf['has_assessment'] is False, "ERROR: has_assessment must be False for new faculty!"
    assert perf['overall_score'] is None, "ERROR: overall_score must be None!"
    assert perf['performance_level'] == "Assessment Not Completed", "ERROR: Level must be 'Assessment Not Completed'!"
    assert len(dash.get('skill_gaps', [])) == 0, "ERROR: skill gaps must be empty before test!"
    print("[PASS] Initial Dashboard strictly shows Assessment Not Completed with zero marks.")

    # 4. Fetch Quiz Questions
    quiz_res = requests.get(f"{BASE_URL}/api/performance/quiz/questions", headers=headers)
    assert quiz_res.status_code == 200, f"Quiz fetch failed: {quiz_res.status_code}"
    quiz_data = quiz_res.json()
    questions = quiz_data['questions']
    print(f"Personalized Track: {quiz_data['track_title']}")
    print(f"Total Questions:   {quiz_data['total_questions']}")
    assert quiz_data['track_code'] == 'foundation', f"Expected foundation track for Asst Prof 2 yrs exp!"
    assert len(questions) == 20, f"Expected 20 questions, got {len(questions)}"
    for q in questions:
        assert 'correct_option' not in q, "SECURITY FLAW: correct_option leaked to client!"
        assert 'explanation' not in q, "SECURITY FLAW: explanation leaked to client!"
    print("[PASS] Personalized 20 examination questions retrieved without leaking answers.")

    # 5. Submit Manual Answers
    # Answer 18 out of 20 questions correctly
    # Let's see: Teaching 4/5 (80%), Research 4/5 (80%), Training 5/5 (100%), Activities 5/5 (100%)
    # Answers map:
    answers = {
        "FT_T01": "B", # Correct
        "FT_T02": "B", # Correct
        "FT_T03": "B", # Correct
        "FT_T04": "B", # Correct
        "FT_T05": "A", # Incorrect intentionally

        "FT_R01": "B", # Correct
        "FT_R02": "B", # Correct
        "FT_R03": "B", # Correct
        "FT_R04": "B", # Correct
        "FT_R05": "A", # Incorrect intentionally

        "FT_TR01": "B", # Correct
        "FT_TR02": "A", # Correct
        "FT_TR03": "B", # Correct
        "FT_TR04": "B", # Correct
        "FT_TR05": "B", # Correct

        "FT_A01": "B", # Correct
        "FT_A02": "B", # Correct
        "FT_A03": "B", # Correct
        "FT_A04": "B", # Correct
        "FT_A05": "B"  # Correct
    }

    sub_res = requests.post(f"{BASE_URL}/api/performance/quiz/submit", headers=headers, json={"answers": answers})
    assert sub_res.status_code == 200, f"Submit failed: {sub_res.status_code}, {sub_res.text}"
    sub_data = sub_res.json()
    print("\n--- Assessment Graded Successfully ---")
    print(f"Overall Score:     {sub_data['overall_score']} / 100")
    print(f"Performance Level: {sub_data['performance_level']}")
    ds = sub_data['dimension_scores']
    print(f"Teaching Score:    {ds['Teaching']['score']} / 100 (Weight: 40%)")
    print(f"Research Score:    {ds['Research']['score']} / 100 (Weight: 30%)")
    print(f"Training Score:    {ds['Training']['score']} / 100 (Weight: 20%)")
    print(f"Activities Score:  {ds['Activities']['score']} / 100 (Weight: 10%)")
    # Expected overall: 0.40*80 + 0.30*80 + 0.20*100 + 0.10*100 = 32 + 24 + 20 + 10 = 86.00
    assert sub_data['overall_score'] == 86.0, f"Expected 86.0, got {sub_data['overall_score']}"
    assert sub_data['performance_level'] == "Very Good", f"Expected Very Good, got {sub_data['performance_level']}"
    assert len(sub_data['review']) == 20, "Expected review for 20 questions"
    print("[PASS] Manual test submission calculated exact formula-weighted scores.")

    # 6. Check Dashboard after test
    dash_after = requests.get(f"{BASE_URL}/api/faculty/dashboard", headers=headers).json()
    perf_after = dash_after['performance']
    print("\nDashboard status after test:")
    print(f"  has_assessment:    {perf_after['has_assessment']}")
    print(f"  overall_score:     {perf_after['overall_score']}")
    print(f"  performance_level: {perf_after['performance_level']}")
    print(f"  skill_gaps:        {len(dash_after['skill_gaps'])} detected")
    print(f"  recommendations:   {len(dash_after['recommendations'])} courses recommended")
    assert perf_after['has_assessment'] is True
    assert perf_after['overall_score'] == 86.0
    assert perf_after['performance_level'] == "Very Good"
    print("[PASS] Dashboard successfully populated with newly graded score, skill gaps, and course recommendations.")

    # 7. Check Performance GET endpoint
    perf_res = requests.get(f"{BASE_URL}/api/performance", headers=headers).json()
    assert perf_res['has_assessment'] is True
    assert perf_res['overall_score'] == 86.0
    assert perf_res['teaching_score'] == 80.0
    assert perf_res['research_score'] == 80.0
    assert perf_res['training_score'] == 100.0
    assert perf_res['activity_score'] == 100.0
    print("[PASS] Performance API confirms consistent assessed state.")

    print("\n" + "=" * 60)
    print("LIVE APPLICATION END-TO-END FLOW VERIFIED 100% SUCCESSFULLY!")
    print("=" * 60)

if __name__ == '__main__':
    test_live_flow()
