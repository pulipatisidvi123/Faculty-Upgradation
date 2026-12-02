import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { adminApi } from '../../api';
import StatCard from '../../components/StatCard';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import {
  Users,
  Award,
  AlertTriangle,
  GraduationCap,
  TrendingUp,
  Building,
  ChevronRight
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  PieChart,
  Pie,
  Cell
} from 'recharts';

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchStatistics = async () => {
      try {
        setLoading(true);
        const res = await adminApi.getStatistics();
        setStats(res.data);
      } catch (err) {
        setError('Failed to load university analytics.');
      } finally {
        setLoading(false);
      }
    };
    fetchStatistics();
  }, []);

  if (loading) return <LoadingSpinner text="Compiling institutional analytics..." />;
  if (!stats) return <Alert type="error" message="Analytics data unavailable." />;

  const pieData = Object.entries(stats.performance_distribution || {}).map(([name, value]) => ({
    name,
    value,
  }));

  const PIE_COLORS = {
    Excellent: '#10b981',
    'Very Good': '#3b82f6',
    Good: '#f59e0b',
    'Needs Improvement': '#f97316',
    'Critical Improvement Needed': '#ef4444',
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">University Analytics & Faculty Governance</h2>
          <p className="text-xs text-slate-500">
            Institutional performance assessment, skill distribution diagnostics, and capacity tracking
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Link
            to="/admin/faculty"
            className="rounded-xl bg-brand-600 px-4 py-2 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors"
          >
            Faculty Directory
          </Link>
        </div>
      </div>

      {error && <Alert type="error" message={error} />}

      {/* KPI Cards Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Faculty"
          value={stats.total_faculty}
          subtitle="Enrolled members"
          icon={Users}
          color="blue"
        />
        <StatCard
          title="Average Performance"
          value={`${stats.average_performance} / 100`}
          subtitle="University aggregate"
          icon={Award}
          color="green"
        />
        <StatCard
          title="Needing Improvement"
          value={stats.needing_improvement_count}
          subtitle="Intervention needed (< 60)"
          icon={AlertTriangle}
          color="rose"
        />
        <StatCard
          title="Training Completion Rate"
          value={`${stats.training_completion_rate}%`}
          subtitle={`${stats.completed_trainings} completed`}
          icon={GraduationCap}
          color="amber"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Department Average Comparison */}
        <div className="lg:col-span-2 rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800">Department Performance Comparison</h3>
            <span className="text-xs text-slate-400">Average Scores</span>
          </div>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.department_statistics}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="code" tick={{ fill: '#64748b', fontSize: 11, fontWeight: 600 }} />
                <YAxis domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 11 }} />
                <Tooltip contentStyle={{ borderRadius: '12px', fontSize: '12px' }} />
                <Bar dataKey="avg_score" fill="#0284c7" radius={[6, 6, 0, 0]} name="Avg Performance" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Performance Tier Distribution */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800">Performance Distribution</h3>
            <span className="text-xs text-slate-400">Tier Breakdown</span>
          </div>
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={45}
                  outerRadius={75}
                  paddingAngle={4}
                  dataKey="value"
                >
                  {pieData.map((entry) => (
                    <Cell key={entry.name} fill={PIE_COLORS[entry.name] || '#94a3b8'} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ borderRadius: '12px', fontSize: '11px' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex flex-wrap gap-2 justify-center text-[10px] font-semibold text-slate-600">
            {pieData.map((entry) => (
              <span key={entry.name} className="flex items-center gap-1">
                <span className="h-2 w-2 rounded-full" style={{ backgroundColor: PIE_COLORS[entry.name] || '#94a3b8' }} />
                {entry.name}: {entry.value}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Two Column Layout: Most Common Skill Gaps & Top Performing Faculty */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Most Common Skill Gaps */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800">Most Common Institutional Skill Gaps</h3>
            <span className="text-xs text-slate-400">Deficits across all departments</span>
          </div>

          <div className="space-y-3">
            {stats.common_skill_gaps?.map((gap, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs">
                <span className="font-bold text-slate-800">{gap.skill}</span>
                <span className="rounded-full bg-rose-100 text-rose-700 font-extrabold px-2.5 py-0.5 text-[10px] border border-rose-200">
                  {gap.count} Faculty Deficits
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Top Performing Faculty */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800">Top Performing Faculty Members</h3>
            <Link to="/admin/faculty" className="text-xs font-semibold text-brand-600 hover:underline flex items-center">
              View All <ChevronRight className="h-3 w-3" />
            </Link>
          </div>

          <div className="space-y-3">
            {stats.top_performing_faculty?.map((fac, idx) => (
              <div key={fac.faculty_id} className="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-100 text-xs">
                <div>
                  <span className="font-bold text-slate-800">{fac.name}</span>
                  <span className="text-slate-400 ml-2">({fac.department})</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="rounded-full bg-emerald-100 text-emerald-800 px-2 py-0.5 text-[10px] font-bold">
                    {fac.overall_score} / 100
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
