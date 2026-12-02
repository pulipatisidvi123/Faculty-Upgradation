import React, { useState, useEffect } from 'react';
import { achievementsApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import BadgeCard from '../../components/BadgeCard';
import { Trophy, Award, Star, TrendingUp, Users, Shield } from 'lucide-react';

const Achievements = () => {
  const [badgesData, setBadgesData] = useState(null);
  const [rewardsData, setRewardsData] = useState(null);
  const [leaderboardData, setLeaderboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('badges');
  const [error, setError] = useState('');

  const loadAchievements = async () => {
    try {
      setLoading(true);
      const [bRes, rRes, lRes] = await Promise.all([
        achievementsApi.getBadges(),
        achievementsApi.getRewards(),
        achievementsApi.getLeaderboard(),
      ]);
      setBadgesData(bRes.data);
      setRewardsData(rRes.data);
      setLeaderboardData(lRes.data);
    } catch (err) {
      setError('Failed to load achievements.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAchievements();
  }, []);

  if (loading) return <LoadingSpinner text="Loading faculty achievements and trophies..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Faculty Motivation & Recognition Center</h2>
          <p className="text-xs text-slate-500">
            Earn badges, collect development points, and view university leaderboard standings
          </p>
        </div>
        <div className="flex items-center gap-2 rounded-2xl bg-amber-50 border border-amber-200 px-4 py-2 text-amber-800 font-black text-sm">
          <Trophy className="h-5 w-5 text-amber-600" />
          <span>{rewardsData?.total_points || 0} Total Points</span>
        </div>
      </div>

      {error && <Alert type="error" message={error} />}

      {/* Tab Navigation */}
      <div className="flex border-b border-slate-200">
        <button
          onClick={() => setActiveTab('badges')}
          className={`px-5 py-2.5 text-xs font-bold transition-colors ${
            activeTab === 'badges'
              ? 'border-b-2 border-brand-600 text-brand-700'
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Badges & Honors ({badgesData?.earned_count || 0}/{badgesData?.total_available || 0})
        </button>
        <button
          onClick={() => setActiveTab('points')}
          className={`px-5 py-2.5 text-xs font-bold transition-colors ${
            activeTab === 'points'
              ? 'border-b-2 border-brand-600 text-brand-700'
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Points Ledger & Rules
        </button>
        <button
          onClick={() => setActiveTab('leaderboard')}
          className={`px-5 py-2.5 text-xs font-bold transition-colors ${
            activeTab === 'leaderboard'
              ? 'border-b-2 border-brand-600 text-brand-700'
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Faculty Leaderboard
        </button>
      </div>

      {/* BADGES TAB */}
      {activeTab === 'badges' && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            {badgesData?.badges.map((badge) => (
              <BadgeCard
                key={badge.id}
                badge={badge}
                isEarned={badge.is_earned}
                awardedAt={badge.awarded_at}
              />
            ))}
          </div>
        </div>
      )}

      {/* POINTS TAB */}
      {activeTab === 'points' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Rules */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">
              Points Earning Rules
            </h3>
            <div className="divide-y divide-slate-100 text-xs">
              {rewardsData?.reward_rules.map((rule) => (
                <div key={rule.id} className="py-2.5 flex items-center justify-between">
                  <span className="text-slate-600">{rule.description}</span>
                  <span className="font-bold text-amber-600 bg-amber-50 px-2 py-0.5 rounded-lg border border-amber-200 shrink-0 ml-2">
                    +{rule.points} pts
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* History Ledger */}
          <div className="lg:col-span-2 rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
            <div className="border-b border-slate-100 px-5 py-3.5 bg-slate-50/50">
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">
                Points History Ledger
              </h3>
            </div>
            <div className="max-h-96 overflow-y-auto divide-y divide-slate-100 text-xs">
              {rewardsData?.points_history.length === 0 ? (
                <div className="p-8 text-center text-slate-400">No points recorded yet.</div>
              ) : (
                rewardsData?.points_history.map((item) => (
                  <div key={item.id} className="p-4 flex items-center justify-between hover:bg-slate-50/50">
                    <div>
                      <p className="font-bold text-slate-800">{item.reason}</p>
                      <p className="text-[11px] text-slate-400 mt-0.5">
                        {item.awarded_at?.split('T')[0]}
                      </p>
                    </div>
                    <span className="font-extrabold text-emerald-600 text-sm">
                      +{item.points_awarded} pts
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* LEADERBOARD TAB */}
      {activeTab === 'leaderboard' && (
        <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
          {!leaderboardData?.enabled ? (
            <div className="p-12 text-center text-slate-500 text-xs space-y-2">
              <Shield className="h-8 w-8 text-slate-400 mx-auto" />
              <p className="font-bold text-slate-700">Leaderboard Privacy Active</p>
              <p>{leaderboardData?.message || 'Faculty leaderboard is disabled by university policy.'}</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-100 bg-slate-50 text-[11px] font-bold text-slate-500 uppercase">
                  <tr>
                    <th className="px-6 py-3">Rank</th>
                    <th className="px-4 py-3">Faculty Name</th>
                    <th className="px-4 py-3">Department</th>
                    <th className="px-4 py-3">Designation</th>
                    <th className="px-4 py-3">Trainings</th>
                    <th className="px-4 py-3">Badges</th>
                    <th className="px-6 py-3 text-right">Total Points</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700">
                  {leaderboardData?.leaderboard.map((row) => (
                    <tr key={row.faculty_id} className="hover:bg-slate-50 transition-colors">
                      <td className="px-6 py-3.5 font-extrabold text-slate-800">
                        {row.rank === 1 ? '🥇 #1' : row.rank === 2 ? '🥈 #2' : row.rank === 3 ? '🥉 #3' : `#${row.rank}`}
                      </td>
                      <td className="px-4 py-3.5 font-bold text-slate-900">{row.name}</td>
                      <td className="px-4 py-3.5">{row.department}</td>
                      <td className="px-4 py-3.5">{row.designation}</td>
                      <td className="px-4 py-3.5">{row.completed_trainings} completed</td>
                      <td className="px-4 py-3.5">{row.badges_count} earned</td>
                      <td className="px-6 py-3.5 text-right font-black text-amber-600">
                        {row.total_points} pts
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default Achievements;
