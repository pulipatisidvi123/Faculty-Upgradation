"""
Database Seeding Script for PRJ_131
Populates:
- 1 Super Admin
- 2 Admins
- 10 Realistic Faculty Members across Departments
- 12 Standard Skill Categories with initial skill levels
- Course Catalog mapped to Skills
- Teaching, Research, Training, and Activity Records
- Performance Assessments & Historical Snapshots
- Goals, Badges, Points, and Sample Recommendations
"""

from datetime import datetime, date, timedelta
from backend.extensions import db, hash_password
from backend.models.user import User
from backend.models.department import Department
from backend.models.faculty import Faculty
from backend.models.skill import Skill, FacultySkill, SKILL_CATEGORIES
from backend.models.course import Course, CourseSkill
from backend.models.capacity import TrainingRecord
from backend.models.performance import (
    PerformanceWeights,
    TeachingRecord,
    ResearchRecord,
    ActivityRecord,
    Assessment,
    PerformanceHistory
)
from backend.models.gamification import Goal, Badge, FacultyBadge, Reward, FacultyReward
from backend.models.settings import SystemSetting
from backend.services.performance_calculator import calculate_overall_assessment
from backend.services.gamification_service import init_default_rewards_and_badges
from backend.services.recommendation_engine import generate_personalized_recommendations

def seed_database():
    print("[Database Seeder] Clearing and seeding fresh demo data...")
    db.drop_all()
    db.create_all()

    # 1. Initialize Default Weights & Settings
    weights = PerformanceWeights(
        teaching_weight=0.40,
        research_weight=0.30,
        training_weight=0.20,
        activity_weight=0.10
    )
    db.session.add(weights)
    SystemSetting.set_value('leaderboard_enabled', 'true', 'Enable public faculty gamification leaderboard')
    SystemSetting.set_value('academic_year', '2025-2026', 'Current active academic year')
    init_default_rewards_and_badges()
    db.session.commit()

    # 2. Seed Departments
    dept_data = [
        ("Computer Science & Engineering", "CSE", "Department of Computer Science and Engineering"),
        ("Artificial Intelligence & Data Science", "AI&DS", "Department of Artificial Intelligence and Data Science"),
        ("Electronics & Communication Engineering", "ECE", "Department of Electronics and Communication"),
        ("Information Technology", "IT", "Department of Information Technology")
    ]
    departments = {}
    for name, code, desc in dept_data:
        d = Department(name=name, code=code, description=desc)
        db.session.add(d)
        departments[code] = d
    db.session.commit()

    # 3. Seed Skills across 12 Categories
    skills_catalog = [
        ("Python Programming", "Programming", "Core and advanced Python language constructs"),
        ("Java Enterprise Architecture", "Programming", "OOP, Spring Boot, Microservices"),
        ("Full-Stack Web Development", "Programming", "Modern React, Node.js, REST APIs"),
        ("Machine Learning Algorithms", "Machine Learning", "Supervised, unsupervised, ensemble methods"),
        ("Deep Learning & Neural Networks", "Artificial Intelligence", "CNN, RNN, Transformers, PyTorch/TensorFlow"),
        ("Generative AI & LLMs", "Artificial Intelligence", "Prompt engineering, RAG, Fine-tuning"),
        ("Data Visualization & Analytics", "Data Science", "Pandas, Matplotlib, Seaborn, Tableau"),
        ("Statistical Inference", "Data Science", "Hypothesis testing, Bayesian modeling, regression"),
        ("AWS & Cloud Architecture", "Cloud Computing", "S3, EC2, Lambda, Serverless deployment"),
        ("DevOps & Docker Containers", "Cloud Computing", "CI/CD pipelines, Docker, Kubernetes"),
        ("Network & Application Security", "Cyber Security", "Penetration testing, encryption, OWASP"),
        ("Ethical Hacking & Cryptography", "Cyber Security", "Public key cryptography, security audits"),
        ("Research Methodology & Grants", "Research", "Formulating hypotheses, grant proposal writing"),
        ("Scopus & SCI Paper Writing", "Academic Writing", "Structuring manuscripts for high-impact journals"),
        ("Interactive Pedagogical Methods", "Teaching", "Flipped classrooms, active learning strategies"),
        ("Curriculum & OBE Design", "Teaching", "Outcome-Based Education, Bloom's taxonomy"),
        ("Technical Presentation & Speech", "Communication", "Conference talks, technical seminars"),
        ("Academic Leadership & Mentoring", "Leadership", "Guiding junior faculty, committee chairing"),
        ("IoT & Embedded Systems", "Emerging Technologies", "Sensors, microcontrollers, edge AI")
    ]
    skills = {}
    for s_name, s_cat, s_desc in skills_catalog:
        s = Skill(name=s_name, category=s_cat, description=s_desc)
        db.session.add(s)
        skills[s_name] = s
    db.session.commit()

    # 4. Seed Course Catalog
    courses_data = [
        ("Applied Machine Learning with Scikit-Learn", "Coursera", "Machine Learning", "Intermediate", 30.0,
         "End-to-end practical machine learning algorithms, model selection, and hyperparameter tuning.",
         [("Machine Learning Algorithms", 25.0), ("Python Programming", 15.0)]),

        ("Deep Learning Specialization with PyTorch", "DeepLearning.AI", "Artificial Intelligence", "Advanced", 40.0,
         "Neural network architectures, backpropagation, CNNs for computer vision, and sequence models.",
         [("Deep Learning & Neural Networks", 30.0), ("Generative AI & LLMs", 20.0)]),

        ("Outcome-Based Education (OBE) & Modern Pedagogy", "NPTEL", "Teaching", "Beginner", 20.0,
         "Course outcome formulation, program educational objectives, and student active learning strategies.",
         [("Interactive Pedagogical Methods", 25.0), ("Curriculum & OBE Design", 30.0)]),

        ("Writing High-Impact SCI & Scopus Research Papers", "IEEE University", "Academic Writing", "Intermediate", 25.0,
         "Step-by-step masterclass on literature review, manuscript structuring, peer review response, and ethical citations.",
         [("Scopus & SCI Paper Writing", 30.0), ("Research Methodology & Grants", 25.0)]),

        ("Cloud Architecture and Container Deployment (Docker & AWS)", "edX", "Cloud Computing", "Intermediate", 35.0,
         "Building scalable containerized applications with Docker and AWS cloud infrastructure.",
         [("AWS & Cloud Architecture", 25.0), ("DevOps & Docker Containers", 30.0)]),

        ("Cyber Security Essentials and Secure Coding", "SANS Institute", "Cyber Security", "Beginner", 25.0,
         "Defensive coding practices, vulnerability management, and network hardening fundamentals.",
         [("Network & Application Security", 30.0), ("Ethical Hacking & Cryptography", 25.0)]),

        ("Advanced Data Analytics & Statistical Modeling", "Coursera", "Data Science", "Advanced", 30.0,
         "Multivariate analysis, statistical inference, hypothesis testing, and big data visualization.",
         [("Data Visualization & Analytics", 25.0), ("Statistical Inference", 30.0)]),

        ("Academic Leadership, Mentorship and Accreditation Prep", "National Institute of Tech", "Leadership", "Advanced", 20.0,
         "Strategic department leadership, fostering faculty research culture, and NBA/NAAC accreditation compliance.",
         [("Academic Leadership & Mentoring", 30.0), ("Curriculum & OBE Design", 20.0)])
    ]

    for title, prov, cat, lvl, dur, desc, sk_reqs in courses_data:
        c = Course(
            title=title,
            provider=prov,
            category=cat,
            level=lvl,
            duration_hours=dur,
            description=desc,
            url=f"https://example.edu/courses/{title.lower().replace(' ', '-')}"
        )
        db.session.add(c)
        db.session.flush()

        for sk_name, gain in sk_reqs:
            if sk_name in skills:
                cs = CourseSkill(course_id=c.id, skill_id=skills[sk_name].id, target_gain=gain)
                db.session.add(cs)
    db.session.commit()

    # 5. Create Super Admin & Admins
    superadmin_user = User(
        name="Dr. Super Admin",
        email="superadmin@university.edu",
        password_hash=hash_password("Admin@123"),
        role="SUPER_ADMIN",
        is_active=True
    )
    db.session.add(superadmin_user)

    admin1 = User(
        name="Prof. Rajesh Verma (Dean Academics)",
        email="admin1@university.edu",
        password_hash=hash_password("Admin@123"),
        role="ADMIN",
        is_active=True
    )
    admin2 = User(
        name="Dr. Meenakshi Sundaram (IQAC Director)",
        email="admin2@university.edu",
        password_hash=hash_password("Admin@123"),
        role="ADMIN",
        is_active=True
    )
    db.session.add_all([admin1, admin2])
    db.session.commit()

    # 6. Seed 10 Faculty Members
    faculty_dataset = [
        {
            "id": "FAC2024001", "name": "Dr. Ananya Sharma", "email": "faculty1@university.edu",
            "dept": "AI&DS", "designation": "Assistant Professor", "qual": "Ph.D. in Artificial Intelligence",
            "exp": 4.5, "interests": "Machine Learning, Deep Learning, Medical Imaging",
            "bio": "Passionate educator exploring applications of deep learning in healthcare.",
            "skills": [
                ("Python Programming", 82.0),
                ("Machine Learning Algorithms", 38.0),  # Intentionally exhibits ML skill gap as required by user flow
                ("Data Visualization & Analytics", 70.0),
                ("Interactive Pedagogical Methods", 68.0),
                ("Scopus & SCI Paper Writing", 52.0)
            ],
            "teaching": {"feedback": 82.0, "attendance": 88.0, "courses": 2, "innovation": 78.0, "pass_pct": 86.0, "outcomes": 80.0},
            "research": {"pubs": 2, "journals": 1, "confs": 2, "citations": 25, "patents": 0, "projects": 1, "grants": 2.5},
            "trainings": [
                ("FDP on Pedagogy and Assessment", "NPTEL", "FDP", 20.0, "Completed", 85.0),
                ("Python for Data Science", "Coursera", "Online Course", 15.0, "Completed", 90.0)
            ],
            "goals": [
                ("Publish 1 SCI Journal in Medical AI", "Publish paper in high impact Q1 journal", "Research", "Semester", date.today() + timedelta(days=90), 45.0),
                ("Complete Deep Learning Certification", "Upskill in deep neural networks", "Training", "Semester", date.today() + timedelta(days=60), 20.0)
            ]
        },
        {
            "id": "FAC2024002", "name": "Prof. Vikram Aditya", "email": "faculty2@university.edu",
            "dept": "CSE", "designation": "Associate Professor", "qual": "Ph.D. in Computer Science",
            "exp": 11.0, "interests": "Distributed Systems, Cloud Architecture, Kubernetes",
            "bio": "Senior researcher and consultant with 11+ years guiding post-graduate scholars.",
            "skills": [
                ("Java Enterprise Architecture", 92.0),
                ("AWS & Cloud Architecture", 88.0),
                ("DevOps & Docker Containers", 85.0),
                ("Research Methodology & Grants", 80.0),
                ("Interactive Pedagogical Methods", 86.0)
            ],
            "teaching": {"feedback": 92.0, "attendance": 92.0, "courses": 3, "innovation": 90.0, "pass_pct": 94.0, "outcomes": 90.0},
            "research": {"pubs": 8, "journals": 5, "confs": 6, "citations": 140, "patents": 2, "projects": 3, "grants": 18.0},
            "trainings": [
                ("Advanced Kubernetes Architecture", "Linux Foundation", "Workshop", 30.0, "Completed", 95.0),
                ("AWS Certified Solutions Architect", "Amazon", "Certification", 40.0, "Completed", 92.0),
                ("Research Grant Writing Masterclass", "DST India", "FDP", 25.0, "Completed", 88.0)
            ],
            "goals": [
                ("File International Cloud Patent", "Submit PCT patent on distributed consensus", "Research", "Annual", date.today() + timedelta(days=150), 75.0)
            ]
        },
        {
            "id": "FAC2024003", "name": "Dr. Sneha Nair", "email": "faculty3@university.edu",
            "dept": "IT", "designation": "Assistant Professor", "qual": "M.Tech, Ph.D.",
            "exp": 3.0, "interests": "Cyber Security, Network Auditing, Cryptography",
            "bio": "Specializes in secure web frameworks and cryptography.",
            "skills": [
                ("Network & Application Security", 55.0),  # Gap
                ("Ethical Hacking & Cryptography", 45.0), # Gap
                ("Full-Stack Web Development", 78.0),
                ("Interactive Pedagogical Methods", 70.0)
            ],
            "teaching": {"feedback": 78.0, "attendance": 82.0, "courses": 2, "innovation": 72.0, "pass_pct": 80.0, "outcomes": 75.0},
            "research": {"pubs": 1, "journals": 0, "confs": 2, "citations": 8, "patents": 0, "projects": 0, "grants": 0.0},
            "trainings": [
                ("Cyber Defense Bootcamp", "CERT-In", "Workshop", 15.0, "Completed", 80.0)
            ],
            "goals": [
                ("Complete CEH Certification", "Prepare and pass certified ethical hacker exam", "Training", "Semester", date.today() + timedelta(days=70), 50.0)
            ]
        },
        {
            "id": "FAC2024004", "name": "Dr. Karthik Ramanathan", "email": "faculty4@university.edu",
            "dept": "ECE", "designation": "Associate Professor", "qual": "Ph.D. in VLSI & Embedded Systems",
            "exp": 9.5, "interests": "IoT Edge Computing, Sensor Networks, Microcontrollers",
            "bio": "Conducts funded research in industrial IoT sensor hubs.",
            "skills": [
                ("IoT & Embedded Systems", 86.0),
                ("Python Programming", 74.0),
                ("Research Methodology & Grants", 78.0),
                ("Interactive Pedagogical Methods", 75.0)
            ],
            "teaching": {"feedback": 85.0, "attendance": 88.0, "courses": 2, "innovation": 80.0, "pass_pct": 88.0, "outcomes": 84.0},
            "research": {"pubs": 5, "journals": 3, "confs": 4, "citations": 85, "patents": 1, "projects": 2, "grants": 12.0},
            "trainings": [
                ("FDP on Embedded Machine Learning", "ARM University", "FDP", 25.0, "Completed", 86.0)
            ],
            "goals": [
                ("Design Low Power IoT Hub Prototype", "Hardware fabrication for sponsored project", "Research", "Semester", date.today() + timedelta(days=40), 90.0)
            ]
        },
        {
            "id": "FAC2024005", "name": "Prof. Rohini Kulkarni", "email": "faculty5@university.edu",
            "dept": "CSE", "designation": "Assistant Professor", "qual": "M.E., Ph.D. Pursuing",
            "exp": 5.0, "interests": "Database Systems, Big Data Analytics, NoSQL",
            "bio": "Focuses on teaching fundamental computer engineering and data stores.",
            "skills": [
                ("Full-Stack Web Development", 82.0),
                ("Data Visualization & Analytics", 50.0), # Gap
                ("Statistical Inference", 42.0),          # Gap
                ("Interactive Pedagogical Methods", 85.0)
            ],
            "teaching": {"feedback": 88.0, "attendance": 90.0, "courses": 2, "innovation": 82.0, "pass_pct": 90.0, "outcomes": 85.0},
            "research": {"pubs": 1, "journals": 1, "confs": 1, "citations": 12, "patents": 0, "projects": 0, "grants": 0.0},
            "trainings": [
                ("Modern Big Data Analytics", "NPTEL", "FDP", 30.0, "Completed", 82.0)
            ],
            "goals": [
                ("Complete PhD Comprehensive Exam", "Clear departmental doctoral milestone", "Research", "Semester", date.today() + timedelta(days=120), 60.0)
            ]
        },
        {
            "id": "FAC2024006", "name": "Dr. Amitav Ghosh", "email": "faculty6@university.edu",
            "dept": "AI&DS", "designation": "Professor & Head", "qual": "Ph.D., Postdoc (NUS)",
            "exp": 16.0, "interests": "Natural Language Processing, Transformer Models, Cognitive AI",
            "bio": "Distinguished professor leading interdisciplinary NLP research labs.",
            "skills": [
                ("Deep Learning & Neural Networks", 95.0),
                ("Generative AI & LLMs", 92.0),
                ("Academic Leadership & Mentoring", 94.0),
                ("Research Methodology & Grants", 96.0),
                ("Interactive Pedagogical Methods", 90.0)
            ],
            "teaching": {"feedback": 94.0, "attendance": 95.0, "courses": 2, "innovation": 92.0, "pass_pct": 98.0, "outcomes": 95.0},
            "research": {"pubs": 18, "journals": 12, "confs": 14, "citations": 620, "patents": 3, "projects": 5, "grants": 45.0},
            "trainings": [
                ("Executive Leadership in Higher Education", "Harvard EdX", "Certification", 40.0, "Completed", 98.0),
                ("Advanced LLM Fine-Tuning & Alignment", "Stanford Online", "Workshop", 30.0, "Completed", 96.0)
            ],
            "goals": [
                ("Launch AI Center of Excellence", "Establish state-of-the-art lab with industry partners", "Academic", "Annual", date.today() + timedelta(days=180), 80.0)
            ]
        },
        {
            "id": "FAC2024007", "name": "Prof. Divya Balakrishnan", "email": "faculty7@university.edu",
            "dept": "IT", "designation": "Assistant Professor", "qual": "M.Tech in IT",
            "exp": 2.5, "interests": "Web Technologies, Human-Computer Interaction",
            "bio": "Early career faculty committed to pedagogical innovation.",
            "skills": [
                ("Full-Stack Web Development", 75.0),
                ("Interactive Pedagogical Methods", 62.0),
                ("AWS & Cloud Architecture", 35.0), # Gap
                ("Scopus & SCI Paper Writing", 30.0) # Gap
            ],
            "teaching": {"feedback": 74.0, "attendance": 80.0, "courses": 2, "innovation": 70.0, "pass_pct": 78.0, "outcomes": 72.0},
            "research": {"pubs": 0, "journals": 0, "confs": 1, "citations": 2, "patents": 0, "projects": 0, "grants": 0.0},
            "trainings": [
                ("Student Centered Pedagogy", "IUCEE", "Workshop", 15.0, "Completed", 78.0)
            ],
            "goals": [
                ("Publish First Scopus Paper", "Complete experimental trial and manuscript draft", "Research", "Annual", date.today() + timedelta(days=200), 30.0)
            ]
        },
        {
            "id": "FAC2024008", "name": "Dr. Pradeep Chandran", "email": "faculty8@university.edu",
            "dept": "ECE", "designation": "Assistant Professor", "qual": "Ph.D. in Communication Systems",
            "exp": 6.0, "interests": "5G Wireless Networks, Signal Processing, MIMO",
            "bio": "Researcher in next-generation wireless communications.",
            "skills": [
                ("Python Programming", 72.0),
                ("IoT & Embedded Systems", 78.0),
                ("Research Methodology & Grants", 70.0),
                ("Deep Learning & Neural Networks", 40.0) # Gap
            ],
            "teaching": {"feedback": 80.0, "attendance": 85.0, "courses": 2, "innovation": 76.0, "pass_pct": 84.0, "outcomes": 80.0},
            "research": {"pubs": 4, "journals": 2, "confs": 3, "citations": 48, "patents": 0, "projects": 1, "grants": 5.0},
            "trainings": [
                ("5G NR Physical Layer FDP", "IIT Madras", "FDP", 30.0, "Completed", 85.0)
            ],
            "goals": [
                ("Submit DST SERB Grant Proposal", "Submit wireless research grant proposal", "Research", "Semester", date.today() + timedelta(days=50), 70.0)
            ]
        },
        {
            "id": "FAC2024009", "name": "Prof. Sandhya Menon", "email": "faculty9@university.edu",
            "dept": "CSE", "designation": "Assistant Professor", "qual": "M.Tech, Ph.D. Pursuing",
            "exp": 4.0, "interests": "Software Engineering, Agile Methodologies, DevOps",
            "bio": "Teaches software design patterns and industry software engineering workflows.",
            "skills": [
                ("Java Enterprise Architecture", 78.0),
                ("DevOps & Docker Containers", 65.0),
                ("Interactive Pedagogical Methods", 76.0),
                ("Scopus & SCI Paper Writing", 38.0) # Gap
            ],
            "teaching": {"feedback": 82.0, "attendance": 86.0, "courses": 2, "innovation": 78.0, "pass_pct": 85.0, "outcomes": 80.0},
            "research": {"pubs": 1, "journals": 0, "confs": 2, "citations": 10, "patents": 0, "projects": 0, "grants": 0.0},
            "trainings": [
                ("Agile Software Delivery Masterclass", "Coursera", "Online Course", 20.0, "Completed", 88.0)
            ],
            "goals": [
                ("Design Virtual Lab Experiments", "Create online simulator for software engineering course", "Teaching", "Semester", date.today() + timedelta(days=45), 85.0)
            ]
        },
        {
            "id": "FAC2024010", "name": "Dr. Harish Narayanan", "email": "faculty10@university.edu",
            "dept": "AI&DS", "designation": "Associate Professor", "qual": "Ph.D. in Data Science",
            "exp": 8.0, "interests": "Big Data Analytics, Graph Mining, Recommender Systems",
            "bio": "Specializes in graph neural networks and recommender models.",
            "skills": [
                ("Machine Learning Algorithms", 88.0),
                ("Data Visualization & Analytics", 90.0),
                ("Statistical Inference", 85.0),
                ("Research Methodology & Grants", 82.0),
                ("Interactive Pedagogical Methods", 84.0)
            ],
            "teaching": {"feedback": 89.0, "attendance": 91.0, "courses": 2, "innovation": 85.0, "pass_pct": 92.0, "outcomes": 88.0},
            "research": {"pubs": 7, "journals": 4, "confs": 5, "citations": 115, "patents": 1, "projects": 2, "grants": 8.5},
            "trainings": [
                ("Graph Neural Networks Symposium", "ACM", "Workshop", 25.0, "Completed", 92.0),
                ("Modern Pedagogy for Higher Education", "NPTEL", "FDP", 20.0, "Completed", 90.0)
            ],
            "goals": [
                ("Organize International Workshop on Recommender Systems", "Lead university workshop series", "Academic", "Annual", date.today() + timedelta(days=130), 55.0)
            ]
        }
    ]

    for item in faculty_dataset:
        user = User(
            name=item["name"],
            email=item["email"],
            password_hash=hash_password("Faculty@123"),
            role="FACULTY",
            is_active=True
        )
        db.session.add(user)
        db.session.flush()

        dept = departments[item["dept"]]
        fac = Faculty(
            faculty_id=item["id"],
            user_id=user.id,
            department_id=dept.id,
            designation=item["designation"],
            qualification=item["qual"],
            experience=item["exp"],
            joining_date=date.today() - timedelta(days=int(item["exp"] * 365)),
            research_interests=item["interests"],
            bio=item["bio"]
        )
        db.session.add(fac)
        db.session.flush()

        # Add Skills
        for sk_name, sk_lvl in item["skills"]:
            if sk_name in skills:
                fs = FacultySkill(faculty_id=fac.faculty_id, skill_id=skills[sk_name].id)
                fs.update_level(sk_lvl)
                db.session.add(fs)

        # Add Teaching Record
        t_data = item["teaching"]
        t_rec = TeachingRecord(
            faculty_id=fac.faculty_id,
            academic_year="2025-2026",
            semester="Odd",
            student_feedback=t_data["feedback"],
            attendance=t_data["attendance"],
            courses_handled=t_data["courses"],
            teaching_innovation=t_data["innovation"],
            pass_percentage=t_data["pass_pct"],
            learning_outcomes=t_data["outcomes"]
        )
        t_rec.calculate_score()
        db.session.add(t_rec)

        # Add Research Record
        r_data = item["research"]
        r_rec = ResearchRecord(
            faculty_id=fac.faculty_id,
            academic_year="2025-2026",
            publications=r_data["pubs"],
            journal_papers=r_data["journals"],
            conference_papers=r_data["confs"],
            citations=r_data["citations"],
            patents=r_data["patents"],
            research_projects=r_data["projects"],
            books_chapters=1,
            grants=r_data["grants"]
        )
        r_rec.calculate_score()
        db.session.add(r_rec)

        # Add Training Records
        for tr_title, tr_prov, tr_cat, tr_dur, tr_stat, tr_score in item["trainings"]:
            tr = TrainingRecord(
                faculty_id=fac.faculty_id,
                title=tr_title,
                provider=tr_prov,
                category=tr_cat,
                start_date=date.today() - timedelta(days=60),
                end_date=date.today() - timedelta(days=30),
                duration_hours=tr_dur,
                completion_status=tr_stat,
                score=tr_score
            )
            db.session.add(tr)

        # Add Activity Record
        act = ActivityRecord(
            faculty_id=fac.faculty_id,
            academic_year="2025-2026",
            activity_type="Department",
            title=f"Department Academic Committee - {item['name'].split()[-1]}",
            description="Coordinating student laboratory sessions and accreditation documentation.",
            role="Coordinator",
            hours_spent=25.0,
            score=82.0
        )
        db.session.add(act)

        # Add Goals
        for g_title, g_desc, g_cat, g_type, g_dl, g_prog in item["goals"]:
            goal = Goal(
                faculty_id=fac.faculty_id,
                title=g_title,
                description=g_desc,
                category=g_cat,
                goal_type=g_type,
                deadline=g_dl,
                progress=g_prog
            )
            goal.check_status()
            db.session.add(goal)

        # Initial point rewards
        reward_record = FacultyReward(
            faculty_id=fac.faculty_id,
            reward_id=1,
            points_awarded=150,
            reason="Initial onboarding and capacity building credit",
            awarded_at=datetime.utcnow() - timedelta(days=20)
        )
        db.session.add(reward_record)

    db.session.commit()

    # 7. Compute Assessment & Historical trends for all Faculty
    print("[Database Seeder] Calculating assessments, badges, and recommendations...")
    for item in faculty_dataset:
        fac_id = item["id"]
        # Prior semester historical snapshot
        hist = PerformanceHistory(
            faculty_id=fac_id,
            period_label="2024-2025 Even",
            overall_score=round(70.0 + (item["exp"] * 1.5), 1),
            teaching_score=75.0,
            research_score=65.0,
            training_score=70.0,
            activity_score=68.0,
            improvement_pct=0.0,
            recorded_at=datetime.utcnow() - timedelta(days=180)
        )
        db.session.add(hist)

        # Calculate current semester assessment
        calculate_overall_assessment(
            faculty_id=fac_id,
            academic_year="2025-2026",
            semester="Odd"
        )

        # Generate Recommendations
        generate_personalized_recommendations(fac_id)

    # Award specific initial badges
    badge1 = Badge.query.filter_by(code='FIRST_TRAINING').first()
    badge2 = Badge.query.filter_by(code='EXCELLENT_TEACHER').first()
    badge3 = Badge.query.filter_by(code='RESEARCH_CONTRIBUTOR').first()

    if badge1:
        db.session.add(FacultyBadge(faculty_id="FAC2024001", badge_id=badge1.id, awarded_at=datetime.utcnow()))
    if badge2:
        db.session.add(FacultyBadge(faculty_id="FAC2024002", badge_id=badge2.id, awarded_at=datetime.utcnow()))
    if badge3:
        db.session.add(FacultyBadge(faculty_id="FAC2024006", badge_id=badge3.id, awarded_at=datetime.utcnow()))

    db.session.commit()
    print("[Database Seeder] Seeding completed successfully! 1 Super Admin, 2 Admins, 10 Faculty populated.")

if __name__ == '__main__':
    from backend.app import create_app
    app = create_app()
    with app.app_context():
        seed_database()
