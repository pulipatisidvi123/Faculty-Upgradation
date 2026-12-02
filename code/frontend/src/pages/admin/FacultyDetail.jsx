import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { adminApi, mlApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import MetricProgress from '../../components/MetricProgress';
import { ArrowLeft, Award, Sparkles, BookOpen, BrainCircuit, Target } from 'lucide-react';

const FacultyDetail = () => {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [mlData, setMlData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const fetchDetail = async () => {
    try {
      setLoading(true);
      const [detailRes, mlRes] = await Promise.all([
        adminApi.getFacultyDetail(id),
        mlApi.predictFaculty(id),
      ]);
      setData(detailRes.data);
      setMlData(mlRes.data);
    } catch (err) {
      setError('Failed to fetch faculty details.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDetail();
  }, [id]);

  const handleAssessFaculty = async () => {
    try {
      setEvaluating(true);
      setError('');
      const res = await adminApi.assessFaculty(id);
      setMessage(res.data.message || 'Assessment evaluated successfully!');
      await fetchDetail();
      setTimeout(() => setMessage(''), 4000);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to evaluate assessment.');
    } finally {
      setEvaluating(false);
    }
  };

  if (loading) return <LoadingSpinner text="Compiling faculty audit view..." />;
  if (!data) return <Alert type="error" message="Faculty record not found." />;

  const f = data.faculty;
  const p = data.latest_assessment;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Link
            to="/admin/faculty"
            className="rounded-xl border border-slate-200 bg-white p-2 text-slate-500 hover:bg-slate-50 hover:text-slate-800 transition-colors"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>
          <div>
            <h2 className="text-xl font-bold text-slate-800">Faculty Audit: {f.name}</h2>
            <p className="text-xs text-slate-500">ID: {f.faculty_id} • {f.department_name} • {f.designation}</p>
          </div>
        </div>
        <button
          onClick={handleAssessFaculty}
          disabled={evaluating}
          className="rounded-xl bg-brand-600 px-4 py-2 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors disabled:opacity-50 flex items-center gap-2 self-start sm:self-auto"
        >
          <Award className="h-4 w-4" />
          <span>{evaluating ? 'Evaluating...' : 'Run Automated Assessment'}</span>
        </button>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Top Profile Summary & ML Recommendation Cluster */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profile Card */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-600 text-white font-extrabold text-lg">
              {f.name.charAt(0)}
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-800">{f.name}</h3>
              <p className="text-xs text-slate-500">{f.qualification}</p>
              <p className="text-[11px] text-slate-400">{f.email}</p>
            </div>
          </div>

          <div className="border-t border-slate-100 pt-3 space-y-2 text-xs">
            <div className="flex justify-between">
              <span className="text-slate-400">Experience:</span>
              <span className="font-bold text-slate-700">{f.experience} Years</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Total Points:</span>
              <span className="font-bold text-amber-600">{f.total_points} pts</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Badges Earned:</span>
              <span className="font-bold text-slate-700">{data.badges.length}</span>
            </div>
          </div>
        </div>

        {/* Real ML Diagnostic Box */}
        <div className="lg:col-span-2 rounded-2xl border border-brand-200 bg-gradient-to-br from-brand-50/50 to-white p-6 shadow-xs space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <BrainCircuit className="h-5 w-5 text-brand-700" />
              <h4 className="text-sm font-bold text-brand-900">
                Machine Learning Upgradation Diagnostic
              </h4>
            </div>
            <span className="rounded-full bg-brand-100 px-2.5 py-0.5 text-xs font-bold text-brand-800">
              Confidence: {mlData?.confidence_percentage}%
            </span>
          </div>

          <p className="text-xs font-bold text-brand-900">
            Target Focus: <span className="underline decoration-brand-400">{mlData?.predicted_category}</span>
          </p>

          <p className="text-xs text-slate-600 leading-relaxed">
            Automated predictive inference trained on empirical teaching performance, research volume, training hours, and competency indicators.
          </p>
        </div>
      </div>

      {/* Latest Performance Breakdown */}
      {p && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800">
              Latest Assessment: {p.academic_year} {p.semester}
            </h3>
            <span className="rounded-full bg-emerald-100 text-emerald-800 px-3 py-0.5 text-xs font-bold">
              Overall: {p.overall_score} / 100 ({p.performance_level})
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 pt-2">
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100">
              <MetricProgress label="Teaching" value={p.teaching_score} weight={40} />
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100">
              <MetricProgress label="Research" value={p.research_score} weight={30} />
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100">
              <MetricProgress label="Training" value={p.training_score} weight={20} />
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100">
              <MetricProgress label="Activities" value={p.activity_score} weight={10} />
            </div>
          </div>
        </div>
      )}

      {/* Two Columns: Skill Gaps and Training Progress */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Identified Skill Gaps */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-3">
          <h3 className="text-sm font-bold text-slate-800">Identified Skill Gaps ({data.skill_gaps.length})</h3>
          <div className="space-y-2 max-h-72 overflow-y-auto">
            {data.skill_gaps.map((gap) => (
              <div key={gap.skill_id} className="p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs flex items-center justify-between">
                <div>
                  <span className="font-bold text-slate-800">{gap.skill_name}</span>
                  <p className="text-[11px] text-slate-400 mt-0.5">Current: {gap.current_level}/100 • Target: 75/100</p>
                </div>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold border ${
                  gap.priority === 'HIGH PRIORITY' ? 'bg-rose-100 text-rose-700 border-rose-200' : 'bg-amber-100 text-amber-700 border-amber-200'
                }`}>
                  {gap.priority}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Training Record History */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-3">
          <h3 className="text-sm font-bold text-slate-800">Capacity Building Portfolio ({data.trainings.length})</h3>
          <div className="space-y-2 max-h-72 overflow-y-auto text-xs">
            {data.trainings.map((t) => (
              <div key={t.id} className="p-3 rounded-xl bg-slate-50 border border-slate-100 flex items-center justify-between">
                <div>
                  <span className="font-bold text-slate-800">{t.title}</span>
                  <p className="text-[11px] text-slate-400 mt-0.5">{t.provider} • {t.duration_hours} hrs</p>
                </div>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                  t.completion_status === 'Completed' ? 'bg-emerald-100 text-emerald-800' : 'bg-blue-100 text-blue-800'
                }`}>
                  {t.completion_status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default FacultyDetail;
