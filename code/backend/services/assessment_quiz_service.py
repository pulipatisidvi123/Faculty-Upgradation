from datetime import datetime
from typing import Dict, List, Any
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.performance import (
    TeachingRecord,
    ResearchRecord,
    ActivityRecord,
    Assessment,
    PerformanceHistory
)
from backend.models.capacity import TrainingRecord
from backend.models.skill import Skill, FacultySkill
from backend.services.performance_calculator import calculate_overall_assessment
from backend.services.gamification_service import evaluate_all_faculty_badges, award_points
from backend.services.skill_gap_detector import detect_skill_gaps
from backend.services.recommendation_engine import generate_personalized_recommendations
from backend.services.audit_service import log_audit, create_notification

FOUNDATION_QUESTIONS = [
    # Teaching (5 Questions, 40% Weight)
    {
        "id": "FT_T01",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "In Outcome-Based Education (OBE), which of the following best defines a Course Outcome (CO)?",
        "options": [
            {"key": "A", "text": "A list of textbook chapters that the instructor intends to lecture on during the semester."},
            {"key": "B", "text": "A clear, measurable statement describing what students should know and be able to demonstrate upon course completion."},
            {"key": "C", "text": "The minimum passing percentage set by the university academic council."},
            {"key": "D", "text": "The numerical grade average earned by students in previous academic batches."}
        ],
        "correct_option": "B",
        "explanation": "Course Outcomes (COs) in OBE are specific, measurable statements articulating student abilities, knowledge, and competencies upon completing the course."
    },
    {
        "id": "FT_T02",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "According to Bloom's Revised Taxonomy, which cognitive action verb belongs to the 'Analyze' cognitive level?",
        "options": [
            {"key": "A", "text": "State the standard definitions verbatim."},
            {"key": "B", "text": "Differentiate and deconstruct system components into constituent parts."},
            {"key": "C", "text": "Memorize the trigonometric lookup tables."},
            {"key": "D", "text": "Duplicate code from the reference textbook without alterations."}
        ],
        "correct_option": "B",
        "explanation": "'Differentiate and deconstruct' requires breaking concepts into component parts and exploring relationships, characteristic of the Analyze level."
    },
    {
        "id": "FT_T03",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "What is the primary instructional goal of the 'Flipped Classroom' pedagogical methodology?",
        "options": [
            {"key": "A", "text": "Eliminating all homework assignments and student examinations completely."},
            {"key": "B", "text": "Moving direct instructional content delivery outside the classroom to utilize class hours for active problem-solving and mentoring."},
            {"key": "C", "text": "Requiring students to teach all syllabus lectures in place of the faculty member."},
            {"key": "D", "text": "Conducting all laboratory experiments virtually without physical equipment."}
        ],
        "correct_option": "B",
        "explanation": "In a flipped classroom, foundational theory is explored pre-class via digital materials, freeing classroom contact hours for interactive problem-solving and higher-order synthesis."
    },
    {
        "id": "FT_T04",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "Which formative assessment tool provides explicit criteria and scoring guidelines across performance gradations?",
        "options": [
            {"key": "A", "text": "An uncurated multiple-choice question pool."},
            {"key": "B", "text": "An analytical rubric specifying performance descriptors for each mastery level."},
            {"key": "C", "text": "A standard roll-call attendance register."},
            {"key": "D", "text": "A cumulative end-semester numerical mark ledger."}
        ],
        "correct_option": "B",
        "explanation": "An analytical rubric provides explicit dimensions, performance criteria, and graduated descriptors to facilitate objective, transparent formative evaluation."
    },
    {
        "id": "FT_T05",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "When a student exhibits consistent disengagement during technical lectures, which pedagogical response is most effective?",
        "options": [
            {"key": "A", "text": "Publicly reprimand the student in the presence of peers to enforce discipline."},
            {"key": "B", "text": "Incorporate active learning pauses (e.g., Think-Pair-Share, peer quizzing) and schedule one-on-one academic counseling."},
            {"key": "C", "text": "Immediately debar the student from laboratory sessions."},
            {"key": "D", "text": "Ignore the disengagement since attendance fulfills institutional mandates."}
        ],
        "correct_option": "B",
        "explanation": "Active learning mechanisms like Think-Pair-Share foster peer engagement, coupled with empathetic academic mentoring to resolve underlying learning hurdles."
    },

    # Research (5 Questions, 30% Weight)
    {
        "id": "FT_R01",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "Which of the following bibliographic databases is recognized globally for curated, peer-reviewed scientific indexing?",
        "options": [
            {"key": "A", "text": "Unverified personal blogging websites."},
            {"key": "B", "text": "Scopus and Web of Science (Clarivate Analytics)."},
            {"key": "C", "text": "Social media discussion threads."},
            {"key": "D", "text": "Commercial torrent distribution networks."}
        ],
        "correct_option": "B",
        "explanation": "Scopus and Web of Science are premier globally accredited abstract and citation databases indexing peer-reviewed academic literature."
    },
    {
        "id": "FT_R02",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "What is the defining characteristic of a 'Predatory Journal' that scholars must avoid?",
        "options": [
            {"key": "A", "text": "Strict double-blind peer review with rigorous revision cycles."},
            {"key": "B", "text": "Demanding exorbitant publishing fees while offering rapid publication without legitimate peer review or editorial oversight."},
            {"key": "C", "text": "Indexed directly in the National Library of Medicine PubMed directory."},
            {"key": "D", "text": "Affiliated with recognized academic societies like IEEE or ACM."}
        ],
        "correct_option": "B",
        "explanation": "Predatory journals exploit the open-access author-pays model by charging fees without providing legitimate editorial peer-review or scholarly vetting."
    },
    {
        "id": "FT_R03",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "What does a researcher's 'h-index' of 6 signify?",
        "options": [
            {"key": "A", "text": "The faculty member has published exactly 6 total papers in their entire lifetime."},
            {"key": "B", "text": "The faculty member has published at least 6 papers, each of which has received at least 6 citations from other scholarly works."},
            {"key": "C", "text": "The researcher has supervised 6 postgraduate theses."},
            {"key": "D", "text": "The researcher holds 6 registered industrial trademarks."}
        ],
        "correct_option": "B",
        "explanation": "The Hirsch index (h-index) of h denotes that the scholar has published at least h papers that have each been cited at least h times."
    },
    {
        "id": "FT_R04",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "Under research ethics conventions, which action constitutes academic plagiarism?",
        "options": [
            {"key": "A", "text": "Properly citing and synthesizing prior literature with clear attribution."},
            {"key": "B", "text": "Copying phrases, code, or ideas from published sources without quotation marks or bibliographic attribution."},
            {"key": "C", "text": "Publishing original experimental datasets with open research licenses."},
            {"key": "D", "text": "Inviting independent co-authors who contributed substantial empirical work."}
        ],
        "correct_option": "B",
        "explanation": "Plagiarism involves the appropriation of another author's language, thoughts, ideas, or expressions and representing them as one's own original work."
    },
    {
        "id": "FT_R05",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "What is the key prerequisite before disclosing an invention in a public conference paper if a patent is intended?",
        "options": [
            {"key": "A", "text": "Publicizing the complete schematic diagram on personal social media."},
            {"key": "B", "text": "Filing a provisional or complete patent application prior to any public disclosure to preserve novelty."},
            {"key": "C", "text": "Waiting for at least three academic semesters after the paper presentation."},
            {"key": "D", "text": "Renouncing institutional intellectual property rights."}
        ],
        "correct_option": "B",
        "explanation": "Public disclosure prior to filing destroys novelty in most patent jurisdictions; filing before public disclosure protects intellectual property rights."
    },

    # Training & Upskilling (5 Questions, 20% Weight)
    {
        "id": "FT_TR01",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "What does the National Education Policy (NEP 2020) mandate regarding Continuous Professional Development (CPD) for faculty?",
        "options": [
            {"key": "A", "text": "CPD is completely optional and discouraged for teaching faculty."},
            {"key": "B", "text": "Faculty must engage in at least 50 hours of structured CPD annually for pedagogical and leadership enhancement."},
            {"key": "C", "text": "Faculty should only undergo training once every ten academic years."},
            {"key": "D", "text": "CPD is strictly limited to administrative staff members."}
        ],
        "correct_option": "B",
        "explanation": "NEP 2020 emphasizes continuous lifelong teacher education, recommending at least 50 hours of continuous professional development annually."
    },
    {
        "id": "FT_TR02",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "Which Indian government initiative offers certified online SWAYAM/NPTEL MOOC courses for faculty development?",
        "options": [
            {"key": "A", "text": "Ministry of Education (SWAYAM / NPTEL / AICTE-NITTT)."},
            {"key": "B", "text": "Department of Consumer Affairs."},
            {"key": "C", "text": "National Highways Authority of India."},
            {"key": "D", "text": "Reserve Bank of India Monetary Committee."}
        ],
        "correct_option": "A",
        "explanation": "SWAYAM and NPTEL under the Ministry of Education deliver approved FDPs and MOOCs recognized for AICTE Career Advancement Scheme (CAS)."
    },
    {
        "id": "FT_TR03",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "When adopting Generative AI tools (e.g., ChatGPT, Claude) in higher education pedagogy, which ethical principle is critical?",
        "options": [
            {"key": "A", "text": "Submitting unvetted AI outputs as one's own syllabus materials without attribution."},
            {"key": "B", "text": "Transparency in syllabus policies, critical verification of citations, and fostering critical prompt engineering rather than passive copying."},
            {"key": "C", "text": "Forbidding students from ever accessing modern computing tools."},
            {"key": "D", "text": "Automating student final grade grading entirely without human verification."}
        ],
        "correct_option": "B",
        "explanation": "Ethical AI adoption demands critical algorithmic verification, academic transparency, and cultivating higher-order evaluation rather than passive duplication."
    },
    {
        "id": "FT_TR04",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "What is the primary benefit of participating in an AICTE-approved Faculty Development Program (FDP)?",
        "options": [
            {"key": "A", "text": "Exemption from all institutional teaching commitments."},
            {"key": "B", "text": "Acquiring contemporary technical expertise, modern pedagogical tools, and CAS eligibility points."},
            {"key": "C", "text": "Receiving automated academic promotion without peer review."},
            {"key": "D", "text": "Guaranteeing instant research patents."}
        ],
        "correct_option": "B",
        "explanation": "FDPs provide systematic skill upgradation in emerging technical and pedagogical domains while meeting statutory Career Advancement Scheme requirements."
    },
    {
        "id": "FT_TR05",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "How should faculty utilize post-training learnings in departmental practice?",
        "options": [
            {"key": "A", "text": "Archive certificates in a binder without modifying classroom delivery."},
            {"key": "B", "text": "Integrate contemporary tools into laboratory experiments, update course files, and conduct peer knowledge sharing seminars."},
            {"key": "C", "text": "Keep all newly acquired methodologies confidential from colleagues."},
            {"key": "D", "text": "Discard existing university syllabus frameworks unilaterally."}
        ],
        "correct_option": "B",
        "explanation": "Continuous upgradation translates training into classroom curriculum updates, laboratory enhancements, and peer institutional dissemination."
    },

    # Activities (5 Questions, 10% Weight)
    {
        "id": "FT_A01",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "What constitutes an essential component of an accredited Course File according to NBA/NAAC guidelines?",
        "options": [
            {"key": "A", "text": "Only the final semester grade sheet."},
            {"key": "B", "text": "Syllabus, CO-PO mapping matrix, lesson plans, sample assessment tools, and CO attainment calculations."},
            {"key": "C", "text": "A collection of unrelated commercial advertising flyers."},
            {"key": "D", "text": "Faculty personal travel boarding passes."}
        ],
        "correct_option": "B",
        "explanation": "A complete course file documents course articulation, lesson delivery, formative/summative rubrics, student work samples, and quantified CO-PO attainment."
    },
    {
        "id": "FT_A02",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "What is the primary objective of serving as a Faculty Mentor / Proctor to undergraduate students?",
        "options": [
            {"key": "A", "text": "Monitoring and evaluating student personal finances."},
            {"key": "B", "text": "Providing holistic academic guidance, monitoring progress, identifying emotional or learning challenges, and facilitating institutional support."},
            {"key": "C", "text": "Enforcing punitive disciplinary suspensions without inquiry."},
            {"key": "D", "text": "Assigning personal non-academic errands to student mentees."}
        ],
        "correct_option": "B",
        "explanation": "Faculty mentoring provides constructive academic scaffolding, early intervention for at-risk students, and psycho-social guidance throughout university matriculation."
    },
    {
        "id": "FT_A03",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "What role does the Internal Quality Assurance Cell (IQAC) perform in higher education institutions?",
        "options": [
            {"key": "A", "text": "Managing campus cafeteria food procurement."},
            {"key": "B", "text": "Catalyzing quality enhancement benchmarks, coordinating academic audits, and sustaining continuous institutional excellence."},
            {"key": "C", "text": "Administering national political campaigns."},
            {"key": "D", "text": "Supervising vehicle parking allocation."}
        ],
        "correct_option": "B",
        "explanation": "IQAC drives systematic institutional quality benchmarks, academic and administrative audits (AAA), and continuous quality assurance for NAAC accreditation."
    },
    {
        "id": "FT_A04",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "How does faculty participation in Industry-Institute Partnership Cell (IIPC) activities benefit students?",
        "options": [
            {"key": "A", "text": "It limits student exposure to real-world industrial practices."},
            {"key": "B", "text": "It facilitates industrial internships, live capstone projects, expert guest lectures, and updated syllabus alignment."},
            {"key": "C", "text": "It requires students to pay high corporate sponsorship penalties."},
            {"key": "D", "text": "It replaces university degree certificates with commercial flyers."}
        ],
        "correct_option": "B",
        "explanation": "IIPC bridges academia and industry, fostering experiential internships, collaborative R&D, industry-sponsored capstones, and enhanced placement readiness."
    },
    {
        "id": "FT_A05",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "Which practice ensures fair and objective continuous internal evaluation in departmental laboratories?",
        "options": [
            {"key": "A", "text": "Awarding identical maximum marks to every student regardless of experiment conduct."},
            {"key": "B", "text": "Using structured rubrics assessing pre-lab preparation, experimental execution, viva-voce, and timely technical report submission."},
            {"key": "C", "text": "Deciding laboratory marks solely on student personal popularity."},
            {"key": "D", "text": "Postponing all laboratory evaluation to a single verbal conversation."}
        ],
        "correct_option": "B",
        "explanation": "Continuous, rubric-based laboratory evaluation ensures objectivity, transparency, and formative learning across all practical experimentation cycles."
    }
]

ADVANCED_QUESTIONS = [
    # Teaching (5 Questions, 40% Weight)
    {
        "id": "AT_T01",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "When leading an Outcome-Based Education (OBE) curriculum revision, how should Program Educational Objectives (PEOs) relate to Program Outcomes (POs)?",
        "options": [
            {"key": "A", "text": "PEOs must be completely disconnected from POs to ensure academic autonomy."},
            {"key": "B", "text": "PEOs define long-term career/professional achievements (3-5 years post-graduation) that are enabled by the foundational PO competencies attained at graduation."},
            {"key": "C", "text": "PEOs and POs are identical lists of individual textbook chapter headings."},
            {"key": "D", "text": "PEOs solely measure student performance in first-year mathematics courses."}
        ],
        "correct_option": "B",
        "explanation": "PEOs describe the career and professional accomplishments that graduates are expected to achieve 3-5 years after graduation, systematically supported by graduation PO attainment."
    },
    {
        "id": "AT_T02",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "In calculating direct Course Outcome (CO) attainment for NBA accreditation, what is the standard recommended practice?",
        "options": [
            {"key": "A", "text": "Assigning 100% attainment arbitrarily if the department pass percentage exceeds 50%."},
            {"key": "B", "text": "Setting measurable target thresholds (e.g., 60% of students scoring >= 65%) and synthesizing internal assessments and semester end examinations."},
            {"key": "C", "text": "Relying exclusively on qualitative unwritten impressions of the course coordinator."},
            {"key": "D", "text": "Omitting practical laboratory components from all attainment evaluations."}
        ],
        "correct_option": "B",
        "explanation": "NBA direct attainment calculation synthesizes internal continuous evaluation and external end-semester exams against predetermined target threshold percentages."
    },
    {
        "id": "AT_T03",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "Which strategy effectively addresses wide student learning diversity in advanced engineering and scientific subjects?",
        "options": [
            {"key": "A", "text": "Calibrating lectures solely to top-performing students while ignoring slower learners."},
            {"key": "B", "text": "Implementing Differentiated Instruction with remedial bridge modules for slow learners and honors/research capstone tracks for advanced learners."},
            {"key": "C", "text": "Lowering all academic examination standards to the lowest common denominator."},
            {"key": "D", "text": "Discontinuing student feedback collection to avoid identifying gaps."}
        ],
        "correct_option": "B",
        "explanation": "Differentiated instruction accommodates diverse learner profiles by providing targeted remedial scaffolding while challenging advanced students with open-ended research challenges."
    },
    {
        "id": "AT_T04",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "When designing an interdisciplinary postgraduate course under the National Higher Education Qualifications Framework (NHEQF), which principle is vital?",
        "options": [
            {"key": "A", "text": "Rigid disciplinary silos preventing cross-faculty collaboration."},
            {"key": "B", "text": "Modular credit architectures, inquiry-driven problem-based learning, and cross-departmental co-teaching with real-world application."},
            {"key": "C", "text": "Relying solely on century-old legacy textbooks without contemporary research papers."},
            {"key": "D", "text": "Eliminating all project work and practical assignments."}
        ],
        "correct_option": "B",
        "explanation": "NHEQF and NEP 2020 advocate flexible, modular, interdisciplinary curricula anchored in contemporary research, inquiry-based learning, and experiential problem-solving."
    },
    {
        "id": "AT_T05",
        "dimension": "Teaching",
        "dimension_weight": 40,
        "question": "In peer observation and formative evaluation of junior faculty teaching, what constitutes the most constructive supervisory role?",
        "options": [
            {"key": "A", "text": "Punitive criticism during active lecture hours in front of students."},
            {"key": "B", "text": "Collaborative pre-observation goal setting, evidence-based rubric assessment, and post-lecture developmental debriefing."},
            {"key": "C", "text": "Submitting confidential negative reports directly to university management without faculty debriefing."},
            {"key": "D", "text": "Ignoring junior colleagues' pedagogical methods entirely."}
        ],
        "correct_option": "B",
        "explanation": "Constructive pedagogical peer supervision uses structured rubrics, agreed criteria, and empathetic developmental feedback to nurture teaching excellence."
    },

    # Research (5 Questions, 30% Weight)
    {
        "id": "AT_R01",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "When drafting an extramural research proposal for funding agencies like DST, SERB, or CSIR, which component is most critical for peer review clearance?",
        "options": [
            {"key": "A", "text": "Inflating equipment budget estimates without scientific rationale."},
            {"key": "B", "text": "A clear problem formulation, state-of-the-art novelty gap analysis, rigorous methodology, measurable deliverables, and realistic milestones."},
            {"key": "C", "text": "Promising to solve all global scientific challenges within six months."},
            {"key": "D", "text": "Copying literature review sections from Wikipedia."}
        ],
        "correct_option": "B",
        "explanation": "Competitive research proposals require rigorous scientific hypotheses, documented novelty gaps, methodological feasibility, clear work breakdowns, and verifiable deliverables."
    },
    {
        "id": "AT_R02",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "In supervising Ph.D. scholars, what is the primary ethical responsibility of the research supervisor regarding authorship?",
        "options": [
            {"key": "A", "text": "The supervisor should always claim first authorship even if the doctoral scholar conceived and performed the entire experiment."},
            {"key": "B", "text": "Authorship must reflect substantial intellectual and practical contribution, with the scholar appropriately credited as first author for dissertation publications."},
            {"key": "C", "text": "Adding senior administrators as honorary authors who made no scientific contribution."},
            {"key": "D", "text": "Preventing the doctoral scholar from publishing until after graduation."}
        ],
        "correct_option": "B",
        "explanation": "Ethical authorship (ICMJE/COPE guidelines) mandates that authorship order accurately reflects substantial intellectual contribution without gift or honorary inclusions."
    },
    {
        "id": "AT_R03",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "What is the primary difference between a Patent and a Copyright in academic intellectual property?",
        "options": [
            {"key": "A", "text": "A patent protects original creative expression (books, software source code), while copyright protects functional novel technical inventions."},
            {"key": "B", "text": "A patent protects new, non-obvious technical inventions and industrial processes, while copyright protects original works of authorship (literary, artistic, code)."},
            {"key": "C", "text": "Patents last indefinitely for centuries, while copyrights expire within 1 year."},
            {"key": "D", "text": "Copyright requires multi-year international patent office technical examinations."}
        ],
        "correct_option": "B",
        "explanation": "Patents protect novel, non-obvious industrial and technical inventions; copyright protects original tangible expressions of ideas (manuscripts, code, artistic media)."
    },
    {
        "id": "AT_R04",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "Which citation metric evaluates the proportion of an institution's publications cited above the global discipline average?",
        "options": [
            {"key": "A", "text": "Field-Weighted Citation Impact (FWCI) / Category Normalized Citation Impact (CNCI)."},
            {"key": "B", "text": "Total page count of student laboratory journals."},
            {"key": "C", "text": "Number of department photocopier paper reams consumed."},
            {"key": "D", "text": "Unfiltered gross Google search result hits."}
        ],
        "correct_option": "A",
        "explanation": "FWCI (Scopus) and CNCI (Clarivate) normalize citation impact against global discipline averages, publication year, and document type (values >1.0 indicate above global average)."
    },
    {
        "id": "AT_R05",
        "dimension": "Research",
        "dimension_weight": 30,
        "question": "What constitutes Institutional Research Integrity according to UGC and National Research Foundations?",
        "options": [
            {"key": "A", "text": "Suppressing contradictory experimental results to guarantee positive hypothesis confirmation."},
            {"key": "B", "text": "Adhering to ethical clearance boards (IRB/Animal Ethics), open data provenance, conflict of interest disclosures, and anti-plagiarism protocols."},
            {"key": "C", "text": "Encouraging duplicate submissions of the same research manuscript to multiple journals simultaneously."},
            {"key": "D", "text": "Selling student capstone source code to commercial brokers without student consent."}
        ],
        "correct_option": "B",
        "explanation": "Institutional research integrity mandates adherence to ethical review boards, open data validation, transparent conflict disclosures, and strict anti-plagiarism compliance."
    },

    # Training & Upskilling (5 Questions, 20% Weight)
    {
        "id": "AT_TR01",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "In establishing a Departmental Faculty Mentoring & Development Plan, what is the most strategic leadership role?",
        "options": [
            {"key": "A", "text": "Mandating that junior faculty perform all administrative duties so senior faculty can rest."},
            {"key": "B", "text": "Conducting periodic skills needs assessments, matching junior faculty with senior mentors, and aligning upskilling with institutional NBA/NIRF goals."},
            {"key": "C", "text": "Restricting faculty members from attending outside national conferences."},
            {"key": "D", "text": "Eliminating all budget allocations for training and development."}
        ],
        "correct_option": "B",
        "explanation": "Strategic departmental leadership systematically identifies capability gaps, pairs junior faculty with experienced mentors, and aligns capacity building with institutional milestones."
    },
    {
        "id": "AT_TR02",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "Under the National Credit Framework (NCrF) and Academic Bank of Credits (ABC), how should faculty adapt curriculum credits?",
        "options": [
            {"key": "A", "text": "Rejecting credit transfers from recognized online platforms like SWAYAM."},
            {"key": "B", "text": "Facilitating seamless credit recognition for approved MOOCs, vocational apprenticeships, and inter-institutional coursework."},
            {"key": "C", "text": "Demanding duplicate written examinations for previously verified national credits."},
            {"key": "D", "text": "Limiting student degree progression strictly to offline lecture notes."}
        ],
        "correct_option": "B",
        "explanation": "The Academic Bank of Credits (ABC) enables multi-institutional flexibility, allowing students to earn and transfer verified credits from SWAYAM and accredited institutions."
    },
    {
        "id": "AT_TR03",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "What is the primary indicator of successful faculty participation in executive leadership programs (e.g., LEAP - Leadership for Academicians Programme)?",
        "options": [
            {"key": "A", "text": "Displaying the participation certificate in the department corridor without policy implementation."},
            {"key": "B", "text": "Instituting progressive governance reforms, fostering industry collaborations, securing research endowments, and improving accreditation standings."},
            {"key": "C", "text": "Immediate resignation from all academic committee commitments."},
            {"key": "D", "text": "Restricting academic freedom within departmental divisions."}
        ],
        "correct_option": "B",
        "explanation": "Executive academic leadership programs translate into demonstrable institutional transformation: modern governance, expanded endowments, R&D ecosystems, and accreditation success."
    },
    {
        "id": "AT_TR04",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "How should senior academic faculty champion responsible AI governance across their departments?",
        "options": [
            {"key": "A", "text": "Ignoring AI advancements completely and prohibiting student laptops."},
            {"key": "B", "text": "Formulating transparent institutional AI usage guidelines, establishing algorithmic verification protocols, and conducting ethical upskilling workshops."},
            {"key": "C", "text": "Delegating all syllabus revision and paper assessment to automated bots without oversight."},
            {"key": "D", "text": "Opposing student computer literacy initiatives."}
        ],
        "correct_option": "B",
        "explanation": "Senior academic leaders establish thoughtful institutional guardrails, ethical literacy, and pedagogical integration standards for emerging AI tools."
    },
    {
        "id": "AT_TR05",
        "dimension": "Training",
        "dimension_weight": 20,
        "question": "What role does continuous pedagogical training play in sustaining tier-1 engineering accreditation?",
        "options": [
            {"key": "A", "text": "Accreditation evaluators do not consider faculty development activities."},
            {"key": "B", "text": "It serves as key Criterion 5 evidence that faculty maintain technical currency, innovative teaching methods, and student-centric continuous quality improvement."},
            {"key": "C", "text": "It is only required for the head of the department and not for teaching faculty."},
            {"key": "D", "text": "It lowers the institutional ranking in NIRF metrics."}
        ],
        "correct_option": "B",
        "explanation": "Criterion 5 in NBA and NAAC frameworks assesses faculty continuous qualification enhancement, pedagogical upskilling, and active professional development participation."
    },

    # Activities (5 Questions, 10% Weight)
    {
        "id": "AT_A01",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "In preparing the Self-Assessment Report (SAR) for NBA accreditation, what is the role of the Department Academic Coordinator?",
        "options": [
            {"key": "A", "text": "Fabricating student marks and attendance records without documentary proof."},
            {"key": "B", "text": "Consolidating direct/indirect attainment data, verifying continuous quality improvement loops, and maintaining auditable evidence portfolios."},
            {"key": "C", "text": "Canceling all departmental committee meetings during the visit."},
            {"key": "D", "text": "Refusing to meet with visiting peer review committee members."}
        ],
        "correct_option": "B",
        "explanation": "The academic coordinator coordinates SAR compilation, verifying alignment between curriculum design, assessment matrices, and documented continuous improvement actions."
    },
    {
        "id": "AT_A02",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "What is the primary statutory function of the Board of Studies (BoS) or Academic Council in an autonomous institution?",
        "options": [
            {"key": "A", "text": "Approving campus parking rules and security guards."},
            {"key": "B", "text": "Designing, periodically revising, and approving curricula, syllabi, academic regulations, and assessment methodologies aligned with industry needs."},
            {"key": "C", "text": "Setting institutional employee medical insurance rates."},
            {"key": "D", "text": "Managing social media marketing campaigns."}
        ],
        "correct_option": "B",
        "explanation": "The BoS is the statutory academic authority responsible for updating schemes of instruction, course content, evaluation criteria, and emergent discipline specializations."
    },
    {
        "id": "AT_A03",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "How should senior faculty lead the Department Advisory Board (DAB) meetings for continuous quality improvement?",
        "options": [
            {"key": "A", "text": "Convening meetings solely to rubber-stamp pre-written decisions without stakeholder discussion."},
            {"key": "B", "text": "Engaging diverse stakeholders (industry experts, alumni, parents, academics) to critique program outcomes and propose strategic curricular upgrades."},
            {"key": "C", "text": "Excluding industry representatives from curricular feedback."},
            {"key": "D", "text": "Refusing to record meeting minutes or action taken reports."}
        ],
        "correct_option": "B",
        "explanation": "The DAB brings together industry, alumni, and academic leaders to systematically review program educational outcomes and recommend continuous quality enhancements."
    },
    {
        "id": "AT_A04",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "What is the significance of the Action Taken Report (ATR) in academic quality assurance?",
        "options": [
            {"key": "A", "text": "It is an unnecessary bureaucratic form that should be discarded after committee meetings."},
            {"key": "B", "text": "It provides documentary evidence of closed-loop corrective actions taken in response to stakeholder feedback and academic audits."},
            {"key": "C", "text": "It records only financial donations made to the department."},
            {"key": "D", "text": "It lists student disciplinary penalties exclusively."}
        ],
        "correct_option": "B",
        "explanation": "The Action Taken Report (ATR) establishes the 'Do-Check-Act' closed-loop mechanism required by accreditation bodies to prove that feedback leads to concrete improvements."
    },
    {
        "id": "AT_A05",
        "dimension": "Activities",
        "dimension_weight": 10,
        "question": "How can faculty leadership contribute effectively to National Institutional Ranking Framework (NIRF) parameters?",
        "options": [
            {"key": "A", "text": "Focusing solely on one single parameter while neglecting student graduation outcomes."},
            {"key": "B", "text": "Driving excellence across Teaching Learning Resources (TLR), Research & Professional Practice (RPC), Graduation Outcomes (GO), Outreach, and Peer Perception."},
            {"key": "C", "text": "Refusing to upload institutional data to national portals."},
            {"key": "D", "text": "Discouraging students from sitting for competitive national examinations."}
        ],
        "correct_option": "B",
        "explanation": "NIRF rankings aggregate metrics across five core clusters: TLR, RPC, GO, Outreach/Inclusivity, and Perception; faculty leadership drives performance in all pillars."
    }
]

def determine_faculty_track(faculty: Faculty) -> str:
    """
    Personalizes the evaluation track using Designation, Qualification, and Experience.
    Foundation track: Assistant Professor, Lecturer, M.Tech/M.Sc, exp <= 3.0 yrs (and not Ph.D.)
    Advanced track: Associate Professor, Full Professor, Head, Dean, Ph.D., or exp > 3.0 yrs.
    """
    designation = (faculty.designation or '').lower()
    qualification = (faculty.qualification or '').lower()
    exp = float(faculty.experience or 0.0)

    is_phd = any(k in qualification for k in ['ph.d', 'phd', 'doctorate', 'dr.'])
    is_assistant_or_lecturer = any(k in designation for k in ['assistant', 'lecturer', 'tutor', 'fellow'])

    if is_assistant_or_lecturer and not is_phd and exp <= 3.0:
        return 'foundation'

    is_senior_title = ('associate' in designation) or ('professor' in designation and not is_assistant_or_lecturer) or any(k in designation for k in ['head', 'dean', 'director', 'chair', 'hod'])

    if is_senior_title or is_phd or exp > 3.0:
        return 'advanced'
    return 'foundation'

def get_questions_for_faculty(faculty: Faculty) -> Dict[str, Any]:
    """
    Returns the personalized question set for the faculty member,
    WITHOUT exposing the correct options or explanations to the client.
    Reuses the existing active IN_PROGRESS attempt to guarantee stability across refreshes.
    """
    import json
    from backend.models.performance import AssessmentAttempt

    track = determine_faculty_track(faculty)
    raw_questions = ADVANCED_QUESTIONS if track == 'advanced' else FOUNDATION_QUESTIONS
    q_map = {q["id"]: q for q in raw_questions}

    # Check for active in-progress attempt
    active_attempt = AssessmentAttempt.query.filter_by(
        faculty_id=faculty.faculty_id,
        status='IN_PROGRESS'
    ).order_by(AssessmentAttempt.created_at.desc()).first()

    if active_attempt:
        saved_q_ids = []
        try:
            saved_q_ids = json.loads(active_attempt.question_ids) if active_attempt.question_ids else []
        except Exception:
            saved_q_ids = [q["id"] for q in raw_questions]

        selected_pool = [q_map[qid] for qid in saved_q_ids if qid in q_map]
        if len(selected_pool) != len(raw_questions):
            selected_pool = raw_questions

        saved_answers = {}
        try:
            saved_answers = json.loads(active_attempt.submitted_answers) if active_attempt.submitted_answers else {}
        except Exception:
            saved_answers = {}
    else:
        selected_pool = raw_questions
        saved_q_ids = [q["id"] for q in selected_pool]
        saved_answers = {}
        active_attempt = AssessmentAttempt(
            faculty_id=faculty.faculty_id,
            track_code=track,
            status='IN_PROGRESS',
            question_ids=json.dumps(saved_q_ids),
            submitted_answers=json.dumps(saved_answers),
            created_at=datetime.utcnow()
        )
        db.session.add(active_attempt)
        db.session.commit()

    # Strip correct_option and explanation for security
    client_questions = []
    for q in selected_pool:
        client_questions.append({
            "id": q["id"],
            "dimension": q["dimension"],
            "dimension_weight": q["dimension_weight"],
            "question": q["question"],
            "options": q["options"]
        })

    track_title = "Advanced Academic Leadership & Research Track" if track == 'advanced' else "Foundation Pedagogical & Early Career Track"
    track_desc = (
        "Personalized for Associate Professors, Professors, Ph.D. holders, and experienced educators with focus on curriculum leadership, doctoral mentorship, grants, and institutional governance."
        if track == 'advanced' else
        "Personalized for Assistant Professors, Lecturers, Postgraduates, and early career faculty with focus on core pedagogical delivery, active learning, OBE course outcomes, and initial research indexing."
    )

    return {
        "attempt_id": active_attempt.id,
        "track_code": track,
        "track_title": track_title,
        "track_description": track_desc,
        "total_questions": len(client_questions),
        "faculty_context": {
            "name": faculty.user.name if faculty.user else "Faculty",
            "designation": faculty.designation,
            "qualification": faculty.qualification,
            "experience": faculty.experience,
            "department": faculty.department.name if faculty.department else "Academic Division"
        },
        "dimensions": [
            {"dimension": "Teaching", "questions_count": 5, "weight": 40},
            {"dimension": "Research", "questions_count": 5, "weight": 30},
            {"dimension": "Training", "questions_count": 5, "weight": 20},
            {"dimension": "Activities", "questions_count": 5, "weight": 10}
        ],
        "questions": client_questions,
        "saved_answers": saved_answers
    }

def save_draft_answers(faculty: Faculty, draft_answers: Dict[str, str]) -> Dict[str, Any]:
    """
    Saves in-progress draft answers so page refreshes preserve selected options.
    """
    import json
    from backend.models.performance import AssessmentAttempt

    active_attempt = AssessmentAttempt.query.filter_by(
        faculty_id=faculty.faculty_id,
        status='IN_PROGRESS'
    ).order_by(AssessmentAttempt.created_at.desc()).first()

    if not active_attempt:
        track = determine_faculty_track(faculty)
        raw_questions = ADVANCED_QUESTIONS if track == 'advanced' else FOUNDATION_QUESTIONS
        active_attempt = AssessmentAttempt(
            faculty_id=faculty.faculty_id,
            track_code=track,
            status='IN_PROGRESS',
            question_ids=json.dumps([q["id"] for q in raw_questions]),
            submitted_answers=json.dumps(draft_answers or {}),
            created_at=datetime.utcnow()
        )
        db.session.add(active_attempt)
    else:
        active_attempt.submitted_answers = json.dumps(draft_answers or {})

    db.session.commit()
    return {"success": True, "saved_count": len(draft_answers or {})}

def evaluate_and_submit_quiz(faculty: Faculty, user_answers: Dict[str, str], academic_year: str = '2025-2026', semester: str = 'Odd') -> Dict[str, Any]:
    """
    Evaluates the submitted answers, computes dimension and overall marks,
    stores records into the database, initializes faculty skills,
    triggers skill gaps and recommendations, and awards gamification points.
    """
    track = determine_faculty_track(faculty)
    question_pool = ADVANCED_QUESTIONS if track == 'advanced' else FOUNDATION_QUESTIONS

    # Tracking per dimension
    dimension_stats = {
        "Teaching": {"correct": 0, "total": 0, "weight": 0.40},
        "Research": {"correct": 0, "total": 0, "weight": 0.30},
        "Training": {"correct": 0, "total": 0, "weight": 0.20},
        "Activities": {"correct": 0, "total": 0, "weight": 0.10}
    }

    review = []
    total_correct = 0

    for q in question_pool:
        qid = q["id"]
        dim = q["dimension"]
        dimension_stats[dim]["total"] += 1
        correct_key = q["correct_option"].strip().upper()
        submitted_key = str(user_answers.get(qid, '')).strip().upper()

        is_correct = (submitted_key == correct_key)
        if is_correct:
            dimension_stats[dim]["correct"] += 1
            total_correct += 1

        review.append({
            "id": qid,
            "dimension": dim,
            "question": q["question"],
            "options": q["options"],
            "submitted_option": submitted_key or "Not Answered",
            "correct_option": correct_key,
            "is_correct": is_correct,
            "explanation": q["explanation"]
        })

    # Calculate dimension scores out of 100
    t_total = max(1, dimension_stats["Teaching"]["total"])
    t_score = round((dimension_stats["Teaching"]["correct"] / t_total) * 100.0, 2)

    r_total = max(1, dimension_stats["Research"]["total"])
    r_score = round((dimension_stats["Research"]["correct"] / r_total) * 100.0, 2)

    tr_total = max(1, dimension_stats["Training"]["total"])
    tr_score = round((dimension_stats["Training"]["correct"] / tr_total) * 100.0, 2)

    act_total = max(1, dimension_stats["Activities"]["total"])
    act_score = round((dimension_stats["Activities"]["correct"] / act_total) * 100.0, 2)

    # 1. Save or update TeachingRecord
    t_rec = TeachingRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year,
        semester=semester
    ).first()
    if not t_rec:
        t_rec = TeachingRecord(
            faculty_id=faculty.faculty_id,
            academic_year=academic_year,
            semester=semester
        )
        db.session.add(t_rec)

    t_rec.student_feedback = round(max(50.0, t_score * 0.95), 1)
    t_rec.attendance = round(max(70.0, 75.0 + (t_score * 0.2)), 1)
    t_rec.courses_handled = 2 if track == 'foundation' else 3
    t_rec.teaching_innovation = round(t_score, 1)
    t_rec.pass_percentage = round(max(60.0, 70.0 + (t_score * 0.25)), 1)
    t_rec.learning_outcomes = round(t_score, 1)
    t_rec.calculated_teaching_score = t_score

    # 2. Save or update ResearchRecord
    r_rec = ResearchRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year
    ).first()
    if not r_rec:
        r_rec = ResearchRecord(
            faculty_id=faculty.faculty_id,
            academic_year=academic_year
        )
        db.session.add(r_rec)

    r_rec.journal_papers = int(max(0, round(r_score / 25.0)))
    r_rec.conference_papers = int(max(0, round(r_score / 20.0)))
    r_rec.publications = r_rec.journal_papers + r_rec.conference_papers
    r_rec.citations = int(max(0, round(r_score * (1.5 if track == 'advanced' else 0.5))))
    r_rec.patents = 1 if (r_score >= 80 and track == 'advanced') else 0
    r_rec.research_projects = 1 if (r_score >= 70) else 0
    r_rec.calculated_research_score = r_score

    # 3. Save or update TrainingRecord
    train_rec = TrainingRecord.query.filter_by(faculty_id=faculty.faculty_id).first()
    if not train_rec:
        train_rec = TrainingRecord(faculty_id=faculty.faculty_id)
        db.session.add(train_rec)

    train_rec.title = 'AICTE / NITTT Pedagogical & Competency Development' if track == 'foundation' else 'Advanced Academic Leadership & Research Management'
    train_rec.provider = 'National Institute of Technical Teachers Training & Research'
    train_rec.category = 'FDP'
    train_rec.duration_hours = round(max(16.0, 20.0 + (tr_score * 0.3)), 1)
    train_rec.score = tr_score
    train_rec.completion_status = 'Completed'

    # 4. Save or update ActivityRecord
    act_rec = ActivityRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year
    ).first()
    if not act_rec:
        act_rec = ActivityRecord(faculty_id=faculty.faculty_id, academic_year=academic_year)
        db.session.add(act_rec)

    act_rec.activity_type = 'Institutional' if track == 'advanced' else 'Department'
    act_rec.title = 'Institutional Accreditation & Academic Council Portfolio' if track == 'advanced' else 'Departmental Academic & Course File Committee'
    act_rec.role = 'Convenor / Lead' if track == 'advanced' else 'Member'
    act_rec.hours_spent = round(max(10.0, 15.0 + (act_score * 0.35)), 1)
    act_rec.score = act_score

    # 5. Initialize faculty skills scaled to dimension performance
    existing_skills = FacultySkill.query.filter_by(faculty_id=faculty.faculty_id).all()
    if not existing_skills:
        skill_presets = [
            ("Machine Learning Algorithms", min(90.0, max(30.0, r_score * 0.85))),
            ("AWS & Cloud Architecture", min(85.0, max(35.0, r_score * 0.75))),
            ("Curriculum & OBE Design", min(95.0, max(40.0, t_score * 0.95))),
            ("Research Methodology & Grants", min(95.0, max(35.0, r_score * 0.90))),
            ("Network & Application Security", min(85.0, max(35.0, act_score * 0.80)))
        ]
        assigned = set()
        for s_name, s_lvl in skill_presets:
            s_obj = Skill.query.filter_by(name=s_name).first()
            if s_obj and s_obj.id not in assigned:
                assigned.add(s_obj.id)
                fs = FacultySkill(faculty_id=faculty.faculty_id, skill_id=s_obj.id, level=round(s_lvl, 1))
                db.session.add(fs)

    db.session.commit()

    # 6. Calculate overall assessment via weighted engine
    assessment = calculate_overall_assessment(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year,
        semester=semester,
        teaching_score=t_score,
        research_score=r_score,
        training_score=tr_score,
        activity_score=act_score
    )

    import json
    from backend.models.performance import AssessmentAttempt

    assessment.answers = json.dumps(user_answers)
    
    # Mark in-progress attempt as COMPLETED
    active_attempt = AssessmentAttempt.query.filter_by(
        faculty_id=faculty.faculty_id,
        status='IN_PROGRESS'
    ).order_by(AssessmentAttempt.created_at.desc()).first()
    if active_attempt:
        active_attempt.status = 'COMPLETED'
        active_attempt.submitted_answers = json.dumps(user_answers)
        active_attempt.completed_at = datetime.utcnow()
    db.session.commit()

    # 7. Check performance history improvement points
    latest_hist = PerformanceHistory.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(PerformanceHistory.recorded_at.desc()).first()
    if latest_hist and latest_hist.improvement_pct >= 5.0:
        award_points(faculty.faculty_id, 'performance_improvement', f"Improved score by {latest_hist.improvement_pct}%")

    # 8. Evaluate badges
    evaluate_all_faculty_badges(faculty.faculty_id)

    # 9. Detect skill gaps and generate personalized recommendations
    skill_gaps = detect_skill_gaps(faculty.faculty_id)
    recommendations = generate_personalized_recommendations(faculty.faculty_id)

    # 10. Audit log and in-app notification
    if faculty.user_id:
        log_audit(
            faculty.user_id,
            'ASSESSMENT_EXAMINATION_COMPLETED',
            f"Submitted examination ({track.title()} Track). Score: {assessment.overall_score}/100 ({assessment.performance_level})"
        )
        create_notification(
            user_id=faculty.user_id,
            title="Assessment Examination Results Available",
            message=f"You completed the performance assessment examination with an overall score of {assessment.overall_score}/100 ({assessment.performance_level}).",
            notif_type="success",
            link="/faculty/performance"
        )

    return {
        "success": True,
        "message": f"Examination successfully submitted and graded! Your overall score is {assessment.overall_score}/100 ({assessment.performance_level}).",
        "assessment": assessment.to_dict(),
        "overall_score": assessment.overall_score,
        "performance_level": assessment.performance_level,
        "track_code": track,
        "total_questions": len(question_pool),
        "total_correct": total_correct,
        "dimension_scores": {
            "Teaching": {
                "score": t_score,
                "correct": dimension_stats["Teaching"]["correct"],
                "total": dimension_stats["Teaching"]["total"],
                "weight": 40
            },
            "Research": {
                "score": r_score,
                "correct": dimension_stats["Research"]["correct"],
                "total": dimension_stats["Research"]["total"],
                "weight": 30
            },
            "Training": {
                "score": tr_score,
                "correct": dimension_stats["Training"]["correct"],
                "total": dimension_stats["Training"]["total"],
                "weight": 20
            },
            "Activities": {
                "score": act_score,
                "correct": dimension_stats["Activities"]["correct"],
                "total": dimension_stats["Activities"]["total"],
                "weight": 10
            }
        },
        "review": review,
        "skill_gaps_count": len(skill_gaps),
        "recommendations_count": len(recommendations)
    }
