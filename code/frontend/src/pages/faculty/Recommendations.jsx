import React, { useState, useEffect } from 'react';
import { recommendationApi, mlApi } from '../../api';
import { useAuth } from '../../context/AuthContext';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { Sparkles, RefreshCw, CheckCircle, Clock, BookOpen, BrainCircuit } from 'lucide-react';

const Recommendations = () => {
  const { faculty } = useAuth();
  const [recommendations, setRecommendations] = useState([]);
  const [mlInference, setMlInference] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const loadRecommendationsAndMl = async () => {
    try {
      setLoading(true);
      const [recsRes, mlRes] = await Promise.all([
        recommendationApi.getRecommendations(),
        faculty?.faculty_id ? mlApi.predictFaculty(faculty.faculty_id) : Promise.resolve({ data: null }),
      ]);
      setRecommendations(recsRes.data);
      setMlInference(mlRes.data);
    } catch (err) {
      setError('Failed to load personalized recommendations.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRecommendationsAndMl();
  }, [faculty?.faculty_id]);

  const handleRefresh = async () => {
    try {
      setRefreshing(true);
      const res = await recommendationApi.refreshRecommendations();
      setRecommendations(res.data.recommendations || []);
      setMessage('Recommendations refreshed using latest skill proficiencies and goals.');
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError('Refresh failed.');
    } finally {
      setRefreshing(false);
    }
  };

  const handleAccept = async (id) => {
    try {
      await recommendationApi.acceptRecommendation(id);
      setMessage('Recommendation accepted! Course enrollment has been added to your profile.');
      loadRecommendationsAndMl();
      setTimeout(() => setMessage(''), 3500);
    } catch (err) {
      setError('Action failed.');
    }
  };

  const handleDismiss = async (id) => {
    try {
      await recommendationApi.dismissRecommendation(id);
      setRecommendations((prev) => prev.filter((r) => r.id !== id));
    } catch (err) {
      setError('Failed to dismiss recommendation.');
    }
  };

  if (loading) return <LoadingSpinner text="Running AI Recommendation & ML Engine..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-brand-600" />
            <h2 className="text-xl font-bold text-slate-800">Personalized AI Recommendations</h2>
          </div>
          <p className="text-xs text-slate-500">
            Explainable AI course & upskilling recommendations tailored to your detected skill gaps and active goals
          </p>
        </div>
        <button
          onClick={handleRefresh}
          disabled={refreshing}
          className="flex items-center gap-2 rounded-xl bg-white border border-slate-200 px-4 py-2 text-xs font-bold text-slate-700 shadow-xs hover:bg-slate-50 transition-colors disabled:opacity-50"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? 'animate-spin' : ''}`} />
          <span>{refreshing ? 'Recalculating...' : 'Refresh Engine'}</span>
        </button>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Machine Learning Diagnostic Insights Box */}
      {mlInference && (
        <div className="rounded-2xl border border-brand-200 bg-gradient-to-br from-brand-50/60 to-white p-6 shadow-xs space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <BrainCircuit className="h-5 w-5 text-brand-700" />
              <h3 className="text-sm font-bold text-brand-900">
                Machine Learning Classification Output ({mlInference.model_name})
              </h3>
            </div>
            <span className="rounded-full bg-brand-100 text-brand-800 px-3 py-0.5 text-xs font-bold">
              Confidence: {mlInference.confidence_percentage}%
            </span>
          </div>

          <p className="text-xs text-brand-800 font-semibold">
            Target Development Strategy:{' '}
            <span className="underline decoration-brand-400 font-extrabold text-brand-900">
              {mlInference.predicted_category}
            </span>
          </p>

          <p className="text-[11px] text-slate-600 leading-relaxed">
            The trained Scikit-learn predictive model evaluated your teaching scores, research outputs, training history, and competency vectors to predict this optimal career upgradation path.
          </p>
        </div>
      )}

      {/* Recommendations Grid */}
      <div className="space-y-4">
        {recommendations.length === 0 ? (
          <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center text-xs text-slate-400">
            No active course recommendations. Try updating your skill levels or development goals to generate recommendations.
          </div>
        ) : (
          recommendations.map((rec) => {
            const course = rec.course;
            return (
              <div
                key={rec.id}
                className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs hover:border-brand-300 transition-all space-y-3"
              >
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                  <div className="space-y-1.5 flex-1">
                    <div className="flex items-center gap-2">
                      <span className="rounded-full bg-brand-50 text-brand-700 border border-brand-200 px-2.5 py-0.5 text-[10px] font-bold">
                        {course?.category}
                      </span>
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-600">
                        {course?.level}
                      </span>
                      <span className="text-[11px] font-bold text-emerald-600 ml-1">
                        Relevance: {rec.recommendation_score}% Match
                      </span>
                    </div>

                    <h4 className="text-base font-bold text-slate-800 leading-snug">
                      {course?.title}
                    </h4>

                    <div className="flex items-center gap-3 text-xs text-slate-500">
                      <span className="font-semibold text-slate-700">{course?.provider}</span>
                      <span>•</span>
                      <span className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {course?.duration_hours} Hours
                      </span>
                    </div>

                    <p className="text-xs text-slate-500 leading-relaxed pt-1">
                      {course?.description}
                    </p>
                  </div>

                  <div className="flex items-center sm:flex-col gap-2 shrink-0">
                    <button
                      onClick={() => handleAccept(rec.id)}
                      className="rounded-xl bg-brand-600 px-4 py-2 text-xs font-bold text-white shadow-xs hover:bg-brand-700 transition-colors"
                    >
                      Accept & Enroll
                    </button>
                    <button
                      onClick={() => handleDismiss(rec.id)}
                      className="rounded-xl bg-slate-100 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-200 transition-colors"
                    >
                      Dismiss
                    </button>
                  </div>
                </div>

                {/* Explainable Rationale Box */}
                <div className="rounded-xl bg-amber-50/70 border border-amber-200/80 p-3 text-xs text-amber-900 flex items-start gap-2">
                  <span className="font-bold text-amber-700 shrink-0">Recommendation Rationale:</span>
                  <span className="leading-relaxed">{rec.reason}</span>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};

export default Recommendations;
