import React, { useState, useEffect } from 'react';
import { achievementsApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import BadgeCard from '../../components/BadgeCard';
import { Trophy, Award } from 'lucide-react';

const RewardsManagement = () => {
  const [rewards, setRewards] = useState([]);
  const [badges, setBadges] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const [rRes, bRes] = await Promise.all([
          achievementsApi.getRewards(),
          achievementsApi.getBadges(),
        ]);
        setRewards(rRes.data.reward_rules || []);
        setBadges(bRes.data.badges || []);
      } catch (err) {
        setError('Failed to load rewards & badges configuration.');
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, []);

  if (loading) return <LoadingSpinner text="Loading reward policies and badges..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">Rewards & Badges Configuration</h2>
        <p className="text-xs text-slate-500">
          Review automated point assignment rules and criteria-based badge definitions
        </p>
      </div>

      {error && <Alert type="error" message={error} />}

      {/* Point Assignment Rules Table */}
      <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
        <div className="border-b border-slate-100 px-6 py-4 bg-slate-50/50">
          <h3 className="text-sm font-bold text-slate-800">Configurable Motivation Point Rules</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-100 bg-slate-50 text-[11px] font-bold text-slate-500 uppercase">
              <tr>
                <th className="px-6 py-3">Action Event</th>
                <th className="px-4 py-3">Description</th>
                <th className="px-4 py-3">Points Credited</th>
                <th className="px-6 py-3 text-right">Rule Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {rewards.map((r) => (
                <tr key={r.id} className="hover:bg-slate-50 transition-colors">
                  <td className="px-6 py-3.5 font-bold font-mono text-slate-800">{r.action_type}</td>
                  <td className="px-4 py-3.5">{r.description}</td>
                  <td className="px-4 py-3.5 font-extrabold text-amber-600 text-sm">+{r.points} pts</td>
                  <td className="px-6 py-3.5 text-right">
                    <span className="rounded-full bg-emerald-100 text-emerald-800 px-2 py-0.5 text-[10px] font-bold">
                      Active
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Badges Catalog */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-slate-800">Automated Badge Definitions</h3>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {badges.map((b) => (
            <BadgeCard key={b.id} badge={b} isEarned={true} />
          ))}
        </div>
      </div>
    </div>
  );
};

export default RewardsManagement;
