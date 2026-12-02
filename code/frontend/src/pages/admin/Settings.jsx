import React, { useState, useEffect } from 'react';
import { adminApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { Settings, Save, CheckCircle, Sliders } from 'lucide-react';

const AdminSettings = () => {
  const [weights, setWeights] = useState({
    teaching_weight: 0.40,
    research_weight: 0.30,
    training_weight: 0.20,
    activity_weight: 0.10,
  });
  const [leaderboardEnabled, setLeaderboardEnabled] = useState(true);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    const loadSettings = async () => {
      try {
        setLoading(true);
        const res = await adminApi.getWeights();
        setWeights(res.data);
      } catch (err) {
        setError('Failed to load performance settings.');
      } finally {
        setLoading(false);
      }
    };
    loadSettings();
  }, []);

  const handleWeightChange = (field, val) => {
    setWeights({ ...weights, [field]: parseFloat(val) || 0.0 });
  };

  const totalSum = Math.round(
    (weights.teaching_weight + weights.research_weight + weights.training_weight + weights.activity_weight) * 100
  );

  const handleSaveWeights = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');

    if (totalSum !== 100) {
      setError(`Weights must sum exactly to 100% (Current sum: ${totalSum}%).`);
      return;
    }

    try {
      setSaving(true);
      await adminApi.updateWeights(weights);
      setMessage('Performance calculation formula weights updated successfully!');
      setTimeout(() => setMessage(''), 3500);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to update weights.');
    } finally {
      setSaving(false);
    }
  };

  const handleToggleLeaderboard = async (e) => {
    const val = e.target.checked;
    setLeaderboardEnabled(val);
    try {
      await adminApi.toggleLeaderboard(val);
      setMessage(`Leaderboard visibility set to ${val ? 'Enabled' : 'Disabled'}.`);
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError('Failed to update leaderboard setting.');
    }
  };

  if (loading) return <LoadingSpinner text="Loading system settings..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">Performance Assessment Settings</h2>
        <p className="text-xs text-slate-500">
          Configure institutional weightage distribution for automatic performance scoring and motivation settings
        </p>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Configurable Formula Weights Card */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-5">
        <div className="flex items-center justify-between border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-sm font-bold text-slate-800">
              Configurable Performance Assessment Formula Weights
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Formula: Overall = (Teaching × W_t) + (Research × W_r) + (Training × W_tr) + (Activities × W_a)
            </p>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-bold ${
              totalSum === 100 ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'
            }`}
          >
            Sum: {totalSum}% / 100%
          </span>
        </div>

        <form onSubmit={handleSaveWeights} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">
                Teaching Weight (Decimal 0.0 - 1.0)
              </label>
              <input
                type="number"
                step="0.05"
                min="0.0"
                max="1.0"
                value={weights.teaching_weight}
                onChange={(e) => handleWeightChange('teaching_weight', e.target.value)}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
              <span className="text-[10px] text-slate-400 mt-1 block">
                Default: 0.40 (40% weightage)
              </span>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">
                Research Weight (Decimal 0.0 - 1.0)
              </label>
              <input
                type="number"
                step="0.05"
                min="0.0"
                max="1.0"
                value={weights.research_weight}
                onChange={(e) => handleWeightChange('research_weight', e.target.value)}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
              <span className="text-[10px] text-slate-400 mt-1 block">
                Default: 0.30 (30% weightage)
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">
                Training & Capacity Weight (Decimal 0.0 - 1.0)
              </label>
              <input
                type="number"
                step="0.05"
                min="0.0"
                max="1.0"
                value={weights.training_weight}
                onChange={(e) => handleWeightChange('training_weight', e.target.value)}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
              <span className="text-[10px] text-slate-400 mt-1 block">
                Default: 0.20 (20% weightage)
              </span>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">
                Academic & Institutional Activities Weight (Decimal 0.0 - 1.0)
              </label>
              <input
                type="number"
                step="0.05"
                min="0.0"
                max="1.0"
                value={weights.activity_weight}
                onChange={(e) => handleWeightChange('activity_weight', e.target.value)}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
              <span className="text-[10px] text-slate-400 mt-1 block">
                Default: 0.10 (10% weightage)
              </span>
            </div>
          </div>

          <div className="flex justify-end pt-2">
            <button
              type="submit"
              disabled={saving || totalSum !== 100}
              className="flex items-center gap-2 rounded-xl bg-brand-600 px-5 py-2.5 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors disabled:opacity-50"
            >
              <Save className="h-4 w-4" />
              <span>{saving ? 'Updating...' : 'Save Configured Weights'}</span>
            </button>
          </div>
        </form>
      </div>

      {/* Privacy and System Toggles */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <h3 className="text-sm font-bold text-slate-800">Faculty Motivation & Privacy Settings</h3>
        <div className="flex items-center justify-between p-3.5 rounded-xl bg-slate-50 border border-slate-100">
          <div>
            <p className="text-xs font-bold text-slate-800">Public Faculty Leaderboard</p>
            <p className="text-[11px] text-slate-500">
              When enabled, faculty members can view anonymized or ranked point standings in their achievement center.
            </p>
          </div>
          <label className="relative inline-flex items-center cursor-pointer">
            <input
              type="checkbox"
              checked={leaderboardEnabled}
              onChange={handleToggleLeaderboard}
              className="sr-only peer"
            />
            <div className="w-11 h-6 bg-slate-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-brand-600"></div>
          </label>
        </div>
      </div>
    </div>
  );
};

export default AdminSettings;
