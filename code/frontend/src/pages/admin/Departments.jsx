import React, { useState, useEffect } from 'react';
import { adminApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { Building, Users, Award, TrendingUp } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts';

const Departments = () => {
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedDept, setSelectedDept] = useState(null);

  useEffect(() => {
    const loadDepartments = async () => {
      try {
        setLoading(true);
        const res = await adminApi.getDepartments();
        setDepartments(res.data);
        if (res.data.length > 0) {
          setSelectedDept(res.data[0]);
        }
      } catch (err) {
        setError('Failed to load department analytics.');
      } finally {
        setLoading(false);
      }
    };
    loadDepartments();
  }, []);

  if (loading) return <LoadingSpinner text="Analyzing departmental performance..." />;

  const comparisonData = departments.map((d) => ({
    name: d.code,
    fullName: d.name,
    Teaching: d.avg_teaching,
    Research: d.avg_research,
    Training: d.avg_training,
    Activities: d.avg_activity,
    Overall: d.avg_overall,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">Department Analytics & Cross-Comparison</h2>
        <p className="text-xs text-slate-500">
          Comparative assessment across Teaching, Research, Training, and Institutional Activities
        </p>
      </div>

      {error && <Alert type="error" message={error} />}

      {/* Comparative Multi-Bar Chart */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-slate-800">Cross-Department Performance Breakdown</h3>
          <span className="text-xs text-slate-400">Score Out of 100</span>
        </div>
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={comparisonData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 11, fontWeight: 600 }} />
              <YAxis domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 11 }} />
              <Tooltip contentStyle={{ borderRadius: '12px', fontSize: '11px' }} />
              <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '8px' }} />
              <Bar dataKey="Teaching" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Research" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Training" fill="#10b981" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Activities" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Department Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {departments.map((d) => (
          <div
            key={d.department_id}
            onClick={() => setSelectedDept(d)}
            className={`cursor-pointer rounded-2xl border p-5 transition-all ${
              selectedDept?.department_id === d.department_id
                ? 'bg-brand-50/50 border-brand-500 shadow-sm ring-1 ring-brand-500'
                : 'bg-white border-slate-200 hover:border-slate-300'
            }`}
          >
            <div className="flex items-center justify-between mb-3">
              <span className="rounded-lg bg-slate-100 text-slate-700 px-2 py-0.5 text-[11px] font-bold">
                {d.code}
              </span>
              <span className="text-xs font-bold text-slate-500">{d.faculty_count} Faculty</span>
            </div>
            <h4 className="text-sm font-bold text-slate-800 line-clamp-1">{d.name}</h4>
            <div className="mt-3 flex items-baseline justify-between">
              <span className="text-xs text-slate-400">Avg Score:</span>
              <span className="text-lg font-black text-brand-700">{d.avg_overall} / 100</span>
            </div>
          </div>
        ))}
      </div>

      {/* Detailed Selected Department Deep Dive */}
      {selectedDept && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-4">
            <div>
              <h3 className="text-base font-bold text-slate-800">
                Department Audit: {selectedDept.name} ({selectedDept.code})
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">Faculty Count: {selectedDept.faculty_count}</p>
            </div>
            <span className="rounded-full bg-brand-100 text-brand-800 px-3 py-1 text-xs font-bold">
              Overall Average: {selectedDept.avg_overall} / 100
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100 text-xs">
              <span className="text-slate-400 uppercase font-semibold text-[10px]">Teaching Avg</span>
              <span className="text-lg font-bold text-slate-800 block mt-1">{selectedDept.avg_teaching} / 100</span>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100 text-xs">
              <span className="text-slate-400 uppercase font-semibold text-[10px]">Research Avg</span>
              <span className="text-lg font-bold text-slate-800 block mt-1">{selectedDept.avg_research} / 100</span>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100 text-xs">
              <span className="text-slate-400 uppercase font-semibold text-[10px]">Training Avg</span>
              <span className="text-lg font-bold text-slate-800 block mt-1">{selectedDept.avg_training} / 100</span>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100 text-xs">
              <span className="text-slate-400 uppercase font-semibold text-[10px]">Activities Avg</span>
              <span className="text-lg font-bold text-slate-800 block mt-1">{selectedDept.avg_activity} / 100</span>
            </div>
          </div>

          <div className="pt-2">
            <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
              Top Diagnostic Skill Gaps in {selectedDept.code}
            </h4>
            <div className="flex flex-wrap gap-2">
              {selectedDept.top_skill_gaps?.map((gap, idx) => (
                <span
                  key={idx}
                  className="rounded-xl bg-rose-50 border border-rose-200 px-3 py-1.5 text-xs text-rose-800 font-bold"
                >
                  {gap.skill} ({gap.count} Faculty)
                </span>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Departments;
