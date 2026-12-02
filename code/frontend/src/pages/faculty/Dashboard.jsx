import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { facultyApi, capacityApi, performanceApi } from '../../api';
import StatCard from '../../components/StatCard';
import MetricProgress from '../../components/MetricProgress';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import {
  Award,
  BookOpen,
  Target,
  Trophy,
  Sparkles,
  TrendingUp,
  AlertTriangle,
  ChevronRight,
  GraduationCap,
  RefreshCw
} from 'lucide-react';
import {
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts';

const FacultyDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [enrollMsg, setEnrollMsg] = useState('');

  const fetchDashboard = async () => {
    try {
      setLoading(true);
      const res = await facultyApi.getDashboard();
      setData(res.data);
    } catch (err) {
      setError('Failed to load dashboard metrics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
  }, []);

  const handleQuickEnroll = async (courseId) => {
    try {
      await capacityApi.enrollCourse(courseId);
      setEnrollMsg('Successfully enrolled in recommended course!');
      fetchDashboard();
      setTimeout(() => setEnrollMsg(''), 4000);
    } catch (err) {
      setError('Enrollment failed.');
    }
  };

  if (loading) return <LoadingSpinner text="Compiling faculty analytics..." />;
  if (!data) return <Alert type="error" message="Dashboard data unavailable" />;

  const p = data.performance;
  const isAssessed = !!p.latest && p.has_assessment !== false && p.overall_score !== null;

  const radarData = isAssessed ? [
    { subject: 'Teaching', score: p.teaching_score || 0, benchmark: 75 },
    { subject: 'Research', score: p.research_score || 0, benchmark: 65 },
    { subject: 'Training', score: p.training_score || 0, benchmark: 70 },
    { subject: 'Activities', score: p.activity_score || 0, benchmark: 65 },
  ] : [];

  const getTierColorClass = (level) => {
    switch (level) {
      case 'Excellent': return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'Very Good': return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'Good': return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'Needs Improvement': return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'Critical Improvement Needed': return 'bg-rose-50 text-rose-700 border-rose-200';
      default: return 'bg-amber-400/20 text-amber-200 border-amber-300/40';
    }
  };

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="rounded-2xl bg-gradient-to-r from-brand-900 via-brand-800 to-brand-700 p-6 sm:p-8 text-white shadow-lg">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <span className="rounded-full bg-white/20 px-2.5 py-0.5 text-xs font-semibold backdrop-blur-xs">
                {data.faculty.designation} • {data.faculty.qualification || 'Education'} • {data.faculty.experience ?? 0} Yrs Exp • {data.faculty.department_code || 'General'}
              </span>
              <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold border ${isAssessed ? getTierColorClass(p.performance_level) : 'bg-amber-400/20 text-amber-200 border-amber-300/40'}`}>
                {isAssessed ? p.performance_level : 'Assessment Not Completed'}
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-black">
              Welcome, {data.faculty.name}!
            </h1>
            <p className="text-xs sm:text-sm text-brand-100 mt-1 max-w-xl">
              {isAssessed
                ? "Capacity building and continuous development workspace. Review skill gaps, progress through recommended modules, and track semester goals."
                : "Your initial performance assessment has not been completed. Complete your assessment to view your performance, skill gaps, recommendations and development insights."}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2.5">
            {!isAssessed ? (
              <Link
                to="/faculty/performance?takeAssessment=true"
                className="rounded-xl bg-amber-400 hover:bg-amber-300 text-slate-900 px-6 py-3 text-xs font-black shadow-lg transition-all flex items-center gap-2 cursor-pointer animate-pulse hover:animate-none"
              >
                <Sparkles className="h-4 w-4 text-slate-900" />
                <span>TAKE ASSESSMENT</span>
              </Link>
            ) : (
              <>
                <Link
                  to="/faculty/performance"
                  className="rounded-xl bg-white/20 hover:bg-white/30 border border-white/30 px-3.5 py-2.5 text-xs font-bold text-white shadow-xs backdrop-blur-xs transition-colors flex items-center gap-1.5"
                >
                  <Sparkles className="h-3.5 w-3.5 text-amber-300" />
                  Performance Engine
                </Link>
                <Link
                  to="/faculty/performance"
                  className="rounded-xl bg-white px-4 py-2.5 text-xs font-bold text-brand-800 shadow-md hover:bg-brand-50 transition-colors"
                >
                  View Assessment
                </Link>
              </>
            )}
          </div>
        </div>
      </div>

      {enrollMsg && <Alert type="success" message={enrollMsg} />}
      {error && <Alert type="error" message={error} />}

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Overall Performance"
          value={isAssessed ? `${p.overall_score} / 100` : "Pending"}
          subtitle={isAssessed ? p.performance_level : "Assessment Not Completed"}
          icon={Award}
          color={isAssessed ? "blue" : "amber"}
          trend={isAssessed ? p.improvement_pct : null}
        />
        <StatCard
          title="Total Points"
          value={data.achievements.total_points}
          subtitle="Development points"
          icon={Trophy}
          color="amber"
        />
        <StatCard
          title="Skill Gaps Detected"
          value={isAssessed ? data.total_gaps_count : 0}
          subtitle={isAssessed ? "Deficits needing attention" : "Assessment required"}
          icon={AlertTriangle}
          color={isAssessed && data.total_gaps_count > 0 ? "rose" : "slate"}
        />
        <StatCard
          title="Badges Unlocked"
          value={`${data.achievements.badges_count}`}
          subtitle="Achievements earned"
          icon={Sparkles}
          color="purple"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Category Breakdown & Progress */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800">Assessment Breakdown</h3>
            <span className={`text-xs font-bold px-2 py-0.5 rounded-full border ${isAssessed ? 'text-slate-500 bg-slate-50 border-slate-200' : 'text-amber-700 bg-amber-50 border-amber-200'}`}>
              {isAssessed ? 'Current Semester' : 'Assessment Not Completed'}
            </span>
          </div>
          {!isAssessed ? (
            <div className="py-8 text-center space-y-4">
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-amber-50 text-amber-600 border border-amber-200">
                <Award className="h-7 w-7" />
              </div>
              <div>
                <h4 className="text-base font-bold text-slate-800">Assessment Not Completed</h4>
                <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                  Your initial performance assessment has not been completed. Complete your assessment to view your performance, skill gaps, recommendations and development insights.
                </p>
              </div>
              <div className="pt-2">
                <Link
                  to="/faculty/performance?takeAssessment=true"
                  className="inline-flex items-center gap-2 rounded-xl bg-amber-400 hover:bg-amber-300 text-slate-900 px-6 py-3 text-xs font-black shadow-md transition-all cursor-pointer"
                >
                  <Sparkles className="h-4 w-4 text-slate-900" />
                  <span>TAKE ASSESSMENT</span>
                </Link>
              </div>
            </div>
          ) : (
            <>
              <div className="space-y-4 pt-2">
                <MetricProgress label="Teaching" value={p.teaching_score} weight={40} showTier />
                <MetricProgress label="Research" value={p.research_score} weight={30} showTier />
                <MetricProgress label="Training & Upskilling" value={p.training_score} weight={20} showTier />
                <MetricProgress label="Academic Activities" value={p.activity_score} weight={10} showTier />
              </div>
              <div className="rounded-xl bg-slate-50 p-3 mt-4 border border-slate-100 text-xs text-slate-500">
                <div className="flex justify-between items-center mb-1">
                  <span>University Average:</span>
                  <span className="font-bold text-slate-700">{p.university_avg_score} / 100</span>
                </div>
                <div className="flex justify-between items-center">
                  <span>Improvement vs Previous:</span>
                  <span className={`font-bold ${p.improvement_pct >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                    {p.improvement_pct > 0 ? `+${p.improvement_pct}%` : `${p.improvement_pct}%`}
                  </span>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Competency Radar Chart */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-bold text-slate-800">Capability Dimension Radar</h3>
            <span className="text-xs text-slate-400">Score vs Target Benchmark</span>
          </div>
          <div className="h-64 w-full">
            {!isAssessed ? (
              <div className="flex flex-col items-center justify-center h-full text-center p-4">
                <div className="h-10 w-10 text-slate-300 mb-2">
                  <GraduationCap className="h-10 w-10" />
                </div>
                <p className="text-xs font-semibold text-slate-600">Radar Chart Pending</p>
                <p className="text-[11px] text-slate-400 mt-1 max-w-xs">
                  Competency dimensions will appear once you submit your first performance assessment.
                </p>
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={radarData}>
                  <PolarGrid stroke="#e2e8f0" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: '#64748b', fontSize: 11, fontWeight: 600 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} stroke="#cbd5e1" />
                  <Radar name="Faculty Score" dataKey="score" stroke="#0284c7" fill="#0284c7" fillOpacity={0.4} />
                  <Radar name="Benchmark" dataKey="benchmark" stroke="#94a3b8" fill="#94a3b8" fillOpacity={0.15} />
                  <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '8px' }} />
                </RadarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* Performance Trend Line Chart */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-bold text-slate-800">Historical Growth Trend</h3>
            <span className="text-xs text-slate-400">Period Trajectory</span>
          </div>
          <div className="h-64 w-full">
            {data.history.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.history}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="period_label" tick={{ fill: '#64748b', fontSize: 10 }} />
                  <YAxis domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 10 }} />
                  <Tooltip contentStyle={{ borderRadius: '12px', fontSize: '12px' }} />
                  <Line type="monotone" dataKey="overall_score" stroke="#0ea5e9" strokeWidth={3} dot={{ r: 4 }} name="Overall" />
                  <Line type="monotone" dataKey="teaching_score" stroke="#10b981" strokeWidth={1.5} dot={false} name="Teaching" />
                  <Line type="monotone" dataKey="research_score" stroke="#f59e0b" strokeWidth={1.5} dot={false} name="Research" />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-slate-400">
                No historical records yet.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Two Column Layout: Detected Skill Gaps & AI Course Recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Prioritized Skill Gaps */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-slate-800">Detected Skill Gaps</h3>
              <p className="text-xs text-slate-400">Automated diagnostic based on competency benchmarks</p>
            </div>
            <Link to="/faculty/skills" className="text-xs font-semibold text-brand-600 hover:underline flex items-center">
              Manage Skills <ChevronRight className="h-3 w-3" />
            </Link>
          </div>

          <div className="space-y-3">
            {data.skill_gaps.length === 0 ? (
              <div className="text-center py-8 text-xs text-slate-400">
                {isAssessed
                  ? "🎉 No high skill deficits detected. All proficiencies meet or exceed baseline criteria."
                  : "Complete your initial assessment to evaluate competencies and identify priority skill gaps."}
              </div>
            ) : (
              data.skill_gaps.map((gap) => (
                <div key={gap.skill_id} className="rounded-xl border border-slate-100 bg-slate-50/70 p-3.5 space-y-2">
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="text-xs font-bold text-slate-800">{gap.skill_name}</span>
                      <span className="text-[10px] text-slate-400 ml-2">({gap.category})</span>
                    </div>
                    <span
                      className={`text-[10px] font-extrabold px-2 py-0.5 rounded-full border ${
                        gap.priority === 'HIGH PRIORITY'
                          ? 'bg-rose-100 text-rose-700 border-rose-200'
                          : gap.priority === 'MEDIUM PRIORITY'
                          ? 'bg-amber-100 text-amber-700 border-amber-200'
                          : 'bg-blue-100 text-blue-700 border-blue-200'
                      }`}
                    >
                      {gap.priority}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-[11px] text-slate-600">
                    <span>Current: <strong>{gap.current_level}/100</strong></span>
                    <span>Target: <strong>{gap.target_level}/100</strong></span>
                    <span className="text-rose-600 font-semibold">Deficit: -{gap.deficit} pts</span>
                  </div>
                  <div className="h-1.5 w-full bg-slate-200 rounded-full overflow-hidden">
                    <div className="h-full bg-amber-500 rounded-full" style={{ width: `${gap.current_level}%` }} />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Personalized AI Recommendations */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-brand-600" />
              <h3 className="text-sm font-bold text-slate-800">AI-Curated Upskilling Modules</h3>
            </div>
            <Link to="/faculty/recommendations" className="text-xs font-semibold text-brand-600 hover:underline flex items-center">
              View All <ChevronRight className="h-3 w-3" />
            </Link>
          </div>

          <div className="space-y-3">
            {data.recommendations.length === 0 ? (
              <div className="text-center py-8 text-xs text-slate-400">
                {isAssessed
                  ? "No new course recommendations pending."
                  : "Complete your initial assessment to receive tailored professional development course recommendations."}
              </div>
            ) : (
              data.recommendations.map((rec) => (
                <div key={rec.id} className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs space-y-2 hover:border-brand-300 transition-colors">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <h4 className="text-xs font-bold text-slate-800 line-clamp-1">{rec.course?.title}</h4>
                      <div className="flex items-center gap-2 mt-1 text-[11px] text-slate-500">
                        <span className="font-semibold text-brand-700">{rec.course?.provider}</span>
                        <span>•</span>
                        <span>{rec.course?.duration_hours} Hours</span>
                        <span>•</span>
                        <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-600">
                          {rec.course?.level}
                        </span>
                      </div>
                    </div>
                    <button
                      onClick={() => handleQuickEnroll(rec.course_id)}
                      className="shrink-0 rounded-lg bg-brand-50 px-3 py-1.5 text-xs font-bold text-brand-700 hover:bg-brand-600 hover:text-white transition-colors"
                    >
                      Enroll
                    </button>
                  </div>
                  {rec.reason && (
                    <p className="text-[11px] text-slate-500 bg-slate-50 rounded-lg p-2 border border-slate-100 italic leading-relaxed">
                      💡 {rec.reason}
                    </p>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Active Goals & Badges Showcase */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Active Goals */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Target className="h-4 w-4 text-emerald-600" />
              <h3 className="text-sm font-bold text-slate-800">Development Goals</h3>
            </div>
            <Link to="/faculty/goals" className="text-xs font-semibold text-brand-600 hover:underline flex items-center">
              All Goals ({data.goals.total}) <ChevronRight className="h-3 w-3" />
            </Link>
          </div>

          <div className="space-y-3">
            {data.goals.list.length === 0 ? (
              <div className="text-center py-6 text-xs text-slate-400">
                No active development goals set. Set a target to earn motivation points!
              </div>
            ) : (
              data.goals.list.map((goal) => (
                <div key={goal.id} className="rounded-xl border border-slate-100 p-3.5 space-y-2 bg-slate-50/50">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-800">{goal.title}</span>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                      goal.status === 'Completed' ? 'bg-emerald-100 text-emerald-700' : 'bg-blue-100 text-blue-700'
                    }`}>
                      {goal.status}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-[11px] text-slate-500">
                    <span>Deadline: {goal.deadline}</span>
                    <span className="font-bold text-slate-700">{goal.progress}%</span>
                  </div>
                  <div className="h-1.5 w-full bg-slate-200 rounded-full overflow-hidden">
                    <div className="h-full bg-emerald-500 rounded-full" style={{ width: `${goal.progress}%` }} />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Badges Earned */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Trophy className="h-4 w-4 text-amber-500" />
              <h3 className="text-sm font-bold text-slate-800">Recent Badges & Recognition</h3>
            </div>
            <Link to="/faculty/achievements" className="text-xs font-semibold text-brand-600 hover:underline flex items-center">
              View Trophy Room <ChevronRight className="h-3 w-3" />
            </Link>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {data.achievements.badges.length === 0 ? (
              <div className="col-span-3 text-center py-6 text-xs text-slate-400">
                Complete training programs and submit publications to unlock badges.
              </div>
            ) : (
              data.achievements.badges.map((b) => (
                <div key={b.id} className="flex flex-col items-center text-center p-3 rounded-xl border border-amber-200 bg-amber-50/30">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-amber-400 text-white font-bold mb-2 shadow-2xs">
                    🏆
                  </div>
                  <span className="text-[11px] font-bold text-slate-800 line-clamp-1">{b.badge_name}</span>
                  <span className="text-[9px] text-slate-400 mt-0.5">{b.awarded_at?.split('T')[0]}</span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default FacultyDashboard;
