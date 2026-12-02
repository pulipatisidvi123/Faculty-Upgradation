import React, { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { performanceApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import {
  Award,
  TrendingUp,
  CheckCircle,
  Sparkles,
  ArrowLeft,
  ArrowRight,
  Check,
  X,
  BookOpen,
  ChevronDown,
  ChevronUp,
  Target,
  FileText,
  AlertTriangle
} from 'lucide-react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts';

const FacultyPerformance = () => {
  const { faculty } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();

  const [assessment, setAssessment] = useState(null);
  const [history, setHistory] = useState([]);
  const [comparison, setComparison] = useState(null);
  const [weights, setWeights] = useState(null);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  // Examination State
  const [examMode, setExamMode] = useState(false);
  const [loadingQuiz, setLoadingQuiz] = useState(false);
  const [quizData, setQuizData] = useState(null);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState({});
  const [submittingQuiz, setSubmittingQuiz] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  const [quizResult, setQuizResult] = useState(null);
  const [showReview, setShowReview] = useState(true);

  const fid = faculty?.faculty_id || 'current';
  const draftKey = `faculty_exam_draft_${fid}`;
  const activeKey = `faculty_exam_active_${fid}`;

  // Launch or resume examination
  const startExam = async () => {
    setError('');
    setMessage('');
    setLoadingQuiz(true);
    setExamMode(true);
    localStorage.setItem(activeKey, 'true');

    try {
      const res = await performanceApi.getQuizQuestions();
      setQuizData(res.data);

      // Restore previously saved draft answers from backend attempt and localStorage
      let localDraft = {};
      try {
        const stored = localStorage.getItem(draftKey);
        if (stored) localDraft = JSON.parse(stored);
      } catch (e) {
        localDraft = {};
      }

      const mergedAnswers = {
        ...(res.data?.saved_answers || {}),
        ...localDraft,
      };

      setSelectedAnswers(mergedAnswers);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to load examination questions.');
      setExamMode(false);
      localStorage.removeItem(activeKey);
    } finally {
      setLoadingQuiz(false);
    }
  };

  // Fetch initial performance state
  const fetchPerformanceData = async () => {
    try {
      setLoading(true);
      const perfRes = await performanceApi.getPerformance();
      const hasAss =
        perfRes.data?.has_assessment &&
        perfRes.data?.assessment &&
        perfRes.data?.overall_score !== null;

      setAssessment(hasAss ? perfRes.data.assessment : null);
      setWeights(perfRes.data?.weights || null);

      if (hasAss) {
        // Clear any lingering active exam draft once assessed
        localStorage.removeItem(activeKey);
        localStorage.removeItem(draftKey);
        const histRes = await performanceApi.getHistory();
        setHistory(histRes.data?.history || []);
        setComparison(histRes.data?.comparison || null);
      } else {
        setHistory([]);
        setComparison(null);

        // Resume in-progress exam if previously active or if url requested
        const wasActive = localStorage.getItem(activeKey) === 'true';
        const urlRequest = searchParams.get('takeAssessment') === 'true';

        if (urlRequest || wasActive) {
          if (urlRequest) {
            setSearchParams({}, { replace: true });
          }
          await startExam();
        }
      }
    } catch (err) {
      setError('Failed to fetch performance data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPerformanceData();
  }, []);

  // Answer selection handler - persists to state, localStorage, and backend draft
  const handleSelectOption = (questionId, optionKey) => {
    const updated = {
      ...selectedAnswers,
      [questionId]: optionKey,
    };
    setSelectedAnswers(updated);
    try {
      localStorage.setItem(draftKey, JSON.stringify(updated));
    } catch (e) {}

    // Asynchronously sync draft to backend attempt
    performanceApi.saveQuizDraft({ answers: updated }).catch(() => {});
  };

  // Submit examination handler
  const handleConfirmSubmitQuiz = async () => {
    setSubmittingQuiz(true);
    setError('');
    setMessage('');
    setShowConfirmModal(false);

    try {
      const payload = {
        answers: selectedAnswers,
        academic_year: '2025-2026',
        semester: 'Odd',
      };

      const res = await performanceApi.submitQuiz(payload);
      setQuizResult(res.data);
      setAssessment(res.data.assessment);
      setMessage(res.data.message || 'Examination evaluated and submitted successfully!');
      setExamMode(false);

      // Clean up draft storage
      localStorage.removeItem(activeKey);
      localStorage.removeItem(draftKey);

      // Refresh overall performance state
      await fetchPerformanceData();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to submit examination.');
    } finally {
      setSubmittingQuiz(false);
    }
  };

  const handleExitExam = () => {
    setExamMode(false);
    localStorage.removeItem(activeKey);
  };

  if (loading) return <LoadingSpinner text="Loading performance records..." />;

  const tW = weights ? weights.teaching_weight * 100 : 40;
  const rW = weights ? weights.research_weight * 100 : 30;
  const trW = weights ? weights.training_weight * 100 : 20;
  const aW = weights ? weights.activity_weight * 100 : 10;

  const hasAssessment =
    !!assessment &&
    assessment.overall_score !== null &&
    assessment.performance_level !== 'Assessment Not Completed';

  const getTierColorClass = (level) => {
    switch (level) {
      case 'Excellent':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'Very Good':
        return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'Good':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'Needs Improvement':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'Critical Improvement Needed':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      default:
        return 'bg-slate-50 text-slate-700 border-slate-200';
    }
  };

  // ==========================================
  // VIEW 1: EXAMINATION MODE
  // ==========================================
  if (examMode) {
    if (loadingQuiz) {
      return <LoadingSpinner text="Preparing your personalized examination..." />;
    }

    if (!quizData || !quizData.questions || quizData.questions.length === 0) {
      return (
        <div className="space-y-4 max-w-xl mx-auto text-center py-12">
          <Alert type="error" message="Unable to load questions for this examination session." />
          <button
            onClick={handleExitExam}
            className="rounded-xl bg-slate-800 px-5 py-2 text-xs font-bold text-white hover:bg-slate-900 cursor-pointer"
          >
            Return to Performance Overview
          </button>
        </div>
      );
    }

    const questions = quizData.questions;
    const currentQ = questions[currentQuestionIndex];
    const answeredCount = Object.keys(selectedAnswers).length;
    const progressPercent = Math.round((answeredCount / questions.length) * 100);
    const isAnswered = !!selectedAnswers[currentQ.id];

    return (
      <div className="space-y-6 max-w-5xl mx-auto pb-12">
        {/* Top Header Card */}
        <div className="rounded-2xl border border-brand-200 bg-white p-6 shadow-sm">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex flex-wrap items-center gap-2 mb-1.5">
                <span className="rounded-full bg-brand-50 border border-brand-200 text-brand-700 px-3 py-0.5 text-xs font-black uppercase tracking-wider">
                  Official Examination
                </span>
                <span className="rounded-full bg-slate-100 text-slate-700 px-3 py-0.5 text-xs font-bold">
                  {quizData.track_title}
                </span>
              </div>
              <h2 className="text-xl sm:text-2xl font-black text-slate-900">
                Faculty Performance Assessment
              </h2>
              <p className="text-xs text-slate-600 mt-1 max-w-2xl">
                Personalized for <strong>{quizData.faculty_context?.name}</strong> (
                {quizData.faculty_context?.designation} • {quizData.faculty_context?.qualification} •{' '}
                {quizData.faculty_context?.experience} yrs exp)
              </p>
            </div>

            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => setShowConfirmModal(true)}
                className="flex items-center gap-2 rounded-xl bg-brand-600 hover:bg-brand-700 text-white px-5 py-2.5 text-xs font-black shadow-md transition-all cursor-pointer"
              >
                <CheckCircle className="h-4 w-4" />
                <span>Submit Assessment</span>
              </button>
              <button
                type="button"
                onClick={handleExitExam}
                className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50 transition-colors cursor-pointer"
              >
                Exit
              </button>
            </div>
          </div>

          {/* Progress Bar & Summary */}
          <div className="mt-5 pt-5 border-t border-slate-100 space-y-2">
            <div className="flex items-center justify-between text-xs font-bold text-slate-600">
              <span>
                Question {currentQuestionIndex + 1} of {questions.length}
              </span>
              <span>
                {answeredCount} of {questions.length} Answered ({progressPercent}%)
              </span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
              <div
                className="bg-brand-600 h-2.5 rounded-full transition-all duration-300"
                style={{ width: `${progressPercent}%` }}
              ></div>
            </div>
          </div>
        </div>

        {/* Quick Question Palette / Navigator */}
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
          <div className="flex items-center justify-between mb-3">
            <p className="text-xs font-bold text-slate-700 uppercase tracking-wider">
              Question Navigator
            </p>
            <div className="flex items-center gap-3 text-[11px] text-slate-500">
              <span className="flex items-center gap-1">
                <span className="h-2.5 w-2.5 rounded-full bg-emerald-500 inline-block"></span>{' '}
                Answered
              </span>
              <span className="flex items-center gap-1">
                <span className="h-2.5 w-2.5 rounded-full bg-brand-600 inline-block"></span> Current
              </span>
              <span className="flex items-center gap-1">
                <span className="h-2.5 w-2.5 rounded-full bg-slate-200 inline-block"></span>{' '}
                Unanswered
              </span>
            </div>
          </div>

          <div className="grid grid-cols-10 sm:grid-cols-20 gap-1.5">
            {questions.map((q, idx) => {
              const isSelected = !!selectedAnswers[q.id];
              const isCurrent = idx === currentQuestionIndex;

              let btnClass = 'bg-slate-100 text-slate-700 hover:bg-slate-200 border-slate-200';
              if (isSelected) {
                btnClass = 'bg-emerald-500 text-white font-black border-emerald-600';
              }
              if (isCurrent) {
                btnClass =
                  'bg-brand-600 text-white font-black ring-2 ring-brand-400 ring-offset-1 border-brand-700';
              }

              return (
                <button
                  key={q.id}
                  onClick={() => setCurrentQuestionIndex(idx)}
                  className={`h-8 rounded-lg text-xs font-bold border transition-all cursor-pointer flex items-center justify-center ${btnClass}`}
                  title={`Question ${idx + 1}: ${q.dimension}`}
                >
                  {idx + 1}
                </button>
              );
            })}
          </div>
        </div>

        {/* Active Question Card */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-xs space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
            <div className="flex items-center gap-2">
              <span className="rounded-lg bg-brand-50 border border-brand-200 text-brand-700 px-3 py-1 text-xs font-black">
                Dimension: {currentQ.dimension} ({currentQ.dimension_weight}% Weight)
              </span>
              <span className="rounded-lg bg-slate-100 text-slate-700 px-2.5 py-1 text-xs font-bold">
                Question {currentQuestionIndex + 1}
              </span>
            </div>
            {isAnswered && (
              <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-600">
                <Check className="h-3.5 w-3.5" /> Answer Recorded
              </span>
            )}
          </div>

          {/* Question Text */}
          <div>
            <h3 className="text-base sm:text-lg font-bold text-slate-900 leading-relaxed">
              {currentQ.question}
            </h3>
          </div>

          {/* Options */}
          <div className="space-y-3 pt-2">
            {currentQ.options.map((opt) => {
              const isChecked = selectedAnswers[currentQ.id] === opt.key;
              return (
                <div
                  key={opt.key}
                  onClick={() => handleSelectOption(currentQ.id, opt.key)}
                  className={`group flex items-start gap-3.5 p-4 rounded-xl border transition-all cursor-pointer ${
                    isChecked
                      ? 'border-brand-500 bg-brand-50/70 shadow-xs'
                      : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50/50 bg-white'
                  }`}
                >
                  <div
                    className={`h-6 w-6 rounded-full border flex items-center justify-center shrink-0 mt-0.5 font-black text-xs transition-colors ${
                      isChecked
                        ? 'border-brand-600 bg-brand-600 text-white'
                        : 'border-slate-300 text-slate-600 group-hover:border-slate-400 bg-white'
                    }`}
                  >
                    {opt.key}
                  </div>
                  <div className="flex-1 text-xs sm:text-sm text-slate-800 leading-relaxed select-none">
                    {opt.text}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Bottom Question Navigation */}
          <div className="flex items-center justify-between pt-6 border-t border-slate-100">
            <button
              type="button"
              disabled={currentQuestionIndex === 0}
              onClick={() => setCurrentQuestionIndex((prev) => Math.max(0, prev - 1))}
              className="flex items-center gap-2 rounded-xl border border-slate-200 px-4 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors cursor-pointer"
            >
              <ArrowLeft className="h-4 w-4" />
              <span>Previous</span>
            </button>

            {currentQuestionIndex < questions.length - 1 ? (
              <button
                type="button"
                onClick={() =>
                  setCurrentQuestionIndex((prev) => Math.min(questions.length - 1, prev + 1))
                }
                className="flex items-center gap-2 rounded-xl bg-slate-800 px-5 py-2.5 text-xs font-bold text-white hover:bg-slate-900 transition-colors cursor-pointer"
              >
                <span>Next Question</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            ) : (
              <button
                type="button"
                onClick={() => setShowConfirmModal(true)}
                className="flex items-center gap-2 rounded-xl bg-brand-600 hover:bg-brand-700 px-6 py-2.5 text-xs font-black text-white shadow-md transition-all cursor-pointer"
              >
                <CheckCircle className="h-4 w-4" />
                <span>Review & Submit</span>
              </button>
            )}
          </div>
        </div>

        {/* Confirmation Modal */}
        {showConfirmModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
            <div className="rounded-2xl bg-white border border-slate-200 shadow-xl max-w-lg w-full p-6 sm:p-8 space-y-5 animate-in fade-in zoom-in duration-200">
              <div className="flex items-center gap-3">
                <div className="h-12 w-12 rounded-xl bg-brand-50 border border-brand-200 text-brand-600 flex items-center justify-center shrink-0">
                  <FileText className="h-6 w-6" />
                </div>
                <div>
                  <h3 className="text-lg font-black text-slate-900">
                    Are you sure you want to submit?
                  </h3>
                  <p className="text-xs text-slate-500">
                    You will not be able to change your answers after submission.
                  </p>
                </div>
              </div>

              <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 space-y-2 text-xs">
                <div className="flex justify-between font-bold text-slate-700">
                  <span>Questions Attempted:</span>
                  <span className="text-brand-700 font-black">
                    {answeredCount} / {questions.length}
                  </span>
                </div>
                {answeredCount < questions.length && (
                  <div className="flex items-start gap-2 text-amber-700 bg-amber-50 p-2.5 rounded-lg border border-amber-200 mt-2">
                    <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
                    <span>
                      You have <strong>{questions.length - answeredCount} unanswered</strong>{' '}
                      question(s). Unanswered questions will receive 0 marks.
                    </span>
                  </div>
                )}
                <p className="text-slate-600 text-[11px] pt-1">
                  Once submitted, the system will grade your answers across all 4 dimensions
                  (Teaching 40%, Research 30%, Training 20%, Activities 10%), record your official
                  performance score, detect skill gaps, and generate your customized upskilling
                  curriculum.
                </p>
              </div>

              <div className="flex items-center justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowConfirmModal(false)}
                  className="rounded-xl border border-slate-200 px-4 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-50 transition-colors cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  disabled={submittingQuiz}
                  onClick={handleConfirmSubmitQuiz}
                  className="flex items-center gap-2 rounded-xl bg-brand-600 hover:bg-brand-700 text-white px-6 py-2.5 text-xs font-black shadow-md transition-all disabled:opacity-50 cursor-pointer"
                >
                  {submittingQuiz ? (
                    <span>Grading Assessment...</span>
                  ) : (
                    <>
                      <CheckCircle className="h-4 w-4" />
                      <span>Confirm & Submit</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  // ==========================================
  // VIEW 2: UNASSESSED LANDING (NOT COMPLETED)
  // ==========================================
  if (!hasAssessment) {
    return (
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-slate-800">Faculty Performance Engine</h2>
            <p className="text-xs text-slate-500">
              Formula-driven evaluation across Teaching ({tW}%), Research ({rW}%), Training ({trW}
              %), and Activities ({aW}%)
            </p>
          </div>
          <div>
            <span className="text-xs font-bold text-amber-800 bg-amber-50 border border-amber-200 px-3 py-1.5 rounded-xl">
              Assessment Not Completed
            </span>
          </div>
        </div>

        {message && <Alert type="success" message={message} />}
        {error && <Alert type="error" message={error} />}

        {/* Hero Unassessed Card */}
        <div className="rounded-2xl border border-amber-200 bg-white p-8 sm:p-12 shadow-sm text-center max-w-3xl mx-auto my-6 space-y-6">
          <div className="inline-flex h-20 w-20 items-center justify-center rounded-2xl bg-amber-50 text-amber-600 border border-amber-200 shadow-xs">
            <Award className="h-10 w-10" />
          </div>

          <div>
            <span className="inline-block rounded-full bg-amber-100 text-amber-800 font-black px-3 py-1 text-xs uppercase tracking-wide mb-2">
              Action Required
            </span>
            <h2 className="text-2xl sm:text-3xl font-black text-slate-900 tracking-tight">
              Assessment Not Completed
            </h2>
            <p className="text-sm text-slate-600 mt-2 max-w-lg mx-auto leading-relaxed">
              Complete your assessment to evaluate your knowledge, skills and development areas.
            </p>
          </div>

          {/* Profile Benchmark Card */}
          <div className="rounded-xl bg-slate-50 border border-slate-200 p-5 text-left max-w-lg mx-auto space-y-3">
            <p className="text-xs font-bold text-slate-700 uppercase tracking-wider">
              Your profile determines your personalized examination track:
            </p>
            <ul className="space-y-2 text-xs text-slate-700">
              <li className="flex items-center gap-2.5">
                <span className="h-2 w-2 rounded-full bg-brand-600"></span>
                <span>
                  <strong>Designation:</strong> {faculty?.designation || 'Academic Faculty'}
                </span>
              </li>
              <li className="flex items-center gap-2.5">
                <span className="h-2 w-2 rounded-full bg-brand-600"></span>
                <span>
                  <strong>Qualification:</strong> {faculty?.qualification || 'Postgraduate'}
                </span>
              </li>
              <li className="flex items-center gap-2.5">
                <span className="h-2 w-2 rounded-full bg-brand-600"></span>
                <span>
                  <strong>Experience:</strong> {faculty?.experience ?? 0} Years
                </span>
              </li>
              <li className="flex items-center gap-2.5">
                <span className="h-2 w-2 rounded-full bg-brand-600"></span>
                <span>
                  <strong>Assessment Structure:</strong> 20 Multiple Choice Questions across
                  Teaching (40%), Research (30%), Training (20%), and Activities (10%).
                </span>
              </li>
            </ul>
          </div>

          <div className="pt-2">
            <button
              type="button"
              onClick={startExam}
              className="inline-flex items-center justify-center gap-2.5 rounded-xl bg-amber-400 hover:bg-amber-300 text-slate-900 px-8 py-3.5 text-sm font-black shadow-lg shadow-amber-400/20 transition-all cursor-pointer transform hover:-translate-y-0.5"
            >
              <Sparkles className="h-5 w-5 text-slate-900" />
              <span>TAKE ASSESSMENT</span>
            </button>
          </div>
        </div>
      </div>
    );
  }

  // ==========================================
  // VIEW 3: ASSESSED SCORECARD & REVIEW VIEW
  // ==========================================
  return (
    <div className="space-y-6 max-w-6xl mx-auto pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Performance Assessment Scorecard</h2>
          <p className="text-xs text-slate-500">
            Formula-driven evaluation across Teaching ({tW}%), Research ({rW}%), Training ({trW}%),
            and Activities ({aW}%)
          </p>
        </div>
        <div>
          <span className="text-sm font-black text-brand-700 bg-brand-50 border border-brand-200 px-3 py-1 rounded-xl">
            Assessment Completed
          </span>
        </div>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Main Scorecard Banner */}
      <div className="rounded-2xl bg-gradient-to-r from-brand-900 via-brand-800 to-brand-700 p-6 sm:p-8 text-white shadow-lg">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <span className="rounded-full bg-white/20 px-3 py-0.5 text-xs font-semibold backdrop-blur-xs">
                Official Assessment
              </span>
              <span
                className={`rounded-full px-3 py-0.5 text-xs font-bold border ${getTierColorClass(
                  assessment.performance_level
                )}`}
              >
                {assessment.performance_level}
              </span>
            </div>
            <h1 className="text-3xl sm:text-4xl font-black">
              {assessment.overall_score} <span className="text-xl font-normal text-brand-200">/ 100</span>
            </h1>
            <p className="text-xs sm:text-sm text-brand-100 mt-2 max-w-xl">
              Evaluated based on your manual assessment examination and academic profile benchmarks (
              {faculty?.designation} • {faculty?.qualification} • {faculty?.experience} yrs exp).
            </p>
          </div>

          {/* Quick Actions */}
          <div className="flex flex-wrap gap-2.5">
            <Link
              to="/faculty/dashboard"
              className="rounded-xl bg-white px-4 py-2.5 text-xs font-bold text-brand-900 shadow-md hover:bg-brand-50 transition-colors flex items-center gap-1.5"
            >
              <Target className="h-4 w-4 text-brand-700" />
              <span>View Dashboard</span>
            </Link>
            <Link
              to="/faculty/skills"
              className="rounded-xl bg-white/20 hover:bg-white/30 border border-white/30 px-4 py-2.5 text-xs font-bold text-white shadow-xs backdrop-blur-xs transition-colors flex items-center gap-1.5"
            >
              <Sparkles className="h-4 w-4 text-amber-300" />
              <span>Skill Gaps</span>
            </Link>
            <Link
              to="/faculty/capacity"
              className="rounded-xl bg-white/20 hover:bg-white/30 border border-white/30 px-4 py-2.5 text-xs font-bold text-white shadow-xs backdrop-blur-xs transition-colors flex items-center gap-1.5"
            >
              <BookOpen className="h-4 w-4 text-emerald-300" />
              <span>Recommended Courses</span>
            </Link>
          </div>
        </div>
      </div>

      {/* 4 Dimension Breakdown Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
              Teaching Score
            </span>
            <span className="text-[10px] font-black text-brand-700 bg-brand-50 px-2 py-0.5 rounded-md">
              Weight: {tW}%
            </span>
          </div>
          <p className="text-2xl font-black text-slate-900">{assessment.teaching_score} / 100</p>
          <div className="mt-2 w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-brand-600 h-1.5 rounded-full"
              style={{ width: `${Math.min(100, assessment.teaching_score || 0)}%` }}
            ></div>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
              Research Score
            </span>
            <span className="text-[10px] font-black text-brand-700 bg-brand-50 px-2 py-0.5 rounded-md">
              Weight: {rW}%
            </span>
          </div>
          <p className="text-2xl font-black text-slate-900">{assessment.research_score} / 100</p>
          <div className="mt-2 w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-purple-600 h-1.5 rounded-full"
              style={{ width: `${Math.min(100, assessment.research_score || 0)}%` }}
            ></div>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
              Training Score
            </span>
            <span className="text-[10px] font-black text-brand-700 bg-brand-50 px-2 py-0.5 rounded-md">
              Weight: {trW}%
            </span>
          </div>
          <p className="text-2xl font-black text-slate-900">{assessment.training_score} / 100</p>
          <div className="mt-2 w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-emerald-600 h-1.5 rounded-full"
              style={{ width: `${Math.min(100, assessment.training_score || 0)}%` }}
            ></div>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
              Activities Score
            </span>
            <span className="text-[10px] font-black text-brand-700 bg-brand-50 px-2 py-0.5 rounded-md">
              Weight: {aW}%
            </span>
          </div>
          <p className="text-2xl font-black text-slate-900">{assessment.activity_score} / 100</p>
          <div className="mt-2 w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-amber-500 h-1.5 rounded-full"
              style={{ width: `${Math.min(100, assessment.activity_score || 0)}%` }}
            ></div>
          </div>
        </div>
      </div>

      {/* Examination Review Section (Shown after submission) */}
      {quizResult?.review && (
        <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
          <div
            onClick={() => setShowReview(!showReview)}
            className="flex items-center justify-between p-5 bg-slate-50/60 border-b border-slate-200 cursor-pointer hover:bg-slate-50 transition-colors"
          >
            <div className="flex items-center gap-2.5">
              <FileText className="h-5 w-5 text-brand-600" />
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  Examination Review & Explanations ({quizResult.total_correct} of{' '}
                  {quizResult.total_questions} Correct)
                </h3>
                <p className="text-xs text-slate-500">
                  Inspect your submitted answers, key rationales, and pedagogical explanations.
                </p>
              </div>
            </div>
            <button className="text-slate-500 cursor-pointer">
              {showReview ? <ChevronUp className="h-5 w-5" /> : <ChevronDown className="h-5 w-5" />}
            </button>
          </div>

          {showReview && (
            <div className="p-5 sm:p-6 space-y-4 divide-y divide-slate-100">
              {quizResult.review.map((item, idx) => (
                <div key={item.id} className="pt-4 first:pt-0 space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-black text-slate-400">Q{idx + 1}.</span>
                      <span className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-bold text-slate-700">
                        {item.dimension}
                      </span>
                    </div>
                    {item.is_correct ? (
                      <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-600 bg-emerald-50 px-2.5 py-0.5 rounded-full border border-emerald-200">
                        <Check className="h-3.5 w-3.5" /> Correct (+1)
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-xs font-bold text-rose-600 bg-rose-50 px-2.5 py-0.5 rounded-full border border-rose-200">
                        <X className="h-3.5 w-3.5" /> Incorrect (0)
                      </span>
                    )}
                  </div>

                  <p className="text-xs sm:text-sm font-bold text-slate-800">{item.question}</p>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                    <div
                      className={`p-2.5 rounded-lg border ${
                        item.is_correct
                          ? 'border-emerald-200 bg-emerald-50/50 text-emerald-900'
                          : 'border-rose-200 bg-rose-50/50 text-rose-900'
                      }`}
                    >
                      <strong>Your Answer:</strong> Option {item.submitted_option}
                    </div>
                    <div className="p-2.5 rounded-lg border border-slate-200 bg-slate-50 text-slate-800">
                      <strong>Correct Answer:</strong> Option {item.correct_option}
                    </div>
                  </div>

                  <p className="text-xs text-slate-600 bg-brand-50/50 border border-brand-100 p-2.5 rounded-lg leading-relaxed">
                    <strong className="text-brand-800">Explanation:</strong> {item.explanation}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Historical Performance Trends */}
      {history.length > 0 && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-slate-800">Performance Trend</h3>
              <p className="text-xs text-slate-500">Historical performance progress over assessment cycles</p>
            </div>
            <TrendingUp className="h-4 w-4 text-brand-600" />
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={history}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="period_label" tick={{ fontSize: 11, fill: '#64748b' }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#64748b' }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    color: '#fff',
                    borderRadius: '8px',
                    fontSize: '12px',
                  }}
                />
                <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '8px' }} />
                <Line
                  type="monotone"
                  dataKey="overall_score"
                  name="Overall"
                  stroke="#1e3a8a"
                  strokeWidth={2.5}
                  dot={{ r: 4 }}
                />
                <Line
                  type="monotone"
                  dataKey="teaching_score"
                  name="Teaching"
                  stroke="#3b82f6"
                  strokeWidth={1.5}
                />
                <Line
                  type="monotone"
                  dataKey="research_score"
                  name="Research"
                  stroke="#a855f7"
                  strokeWidth={1.5}
                />
                <Line
                  type="monotone"
                  dataKey="training_score"
                  name="Training"
                  stroke="#10b981"
                  strokeWidth={1.5}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};

export default FacultyPerformance;
