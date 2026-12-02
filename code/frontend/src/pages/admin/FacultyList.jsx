import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { adminApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { Search, Filter, Eye, Award } from 'lucide-react';

const FacultyList = () => {
  const [faculty, setFaculty] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [search, setSearch] = useState('');
  const [deptFilter, setDeptFilter] = useState('');
  const [perfLevelFilter, setPerfLevelFilter] = useState('');
  const [skillGapFilter, setSkillGapFilter] = useState('');

  const loadFaculty = async () => {
    try {
      setLoading(true);
      const [facRes, deptRes] = await Promise.all([
        adminApi.getFacultyDirectory({
          search,
          department_id: deptFilter,
          performance_level: perfLevelFilter,
          skill_gap: skillGapFilter,
        }),
        adminApi.getDepartments(),
      ]);
      setFaculty(facRes.data.faculty || []);
      setDepartments(deptRes.data || []);
    } catch (err) {
      setError('Failed to fetch faculty directory.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFaculty();
  }, [deptFilter, perfLevelFilter, skillGapFilter]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    loadFaculty();
  };

  const getTierBadge = (level) => {
    switch (level) {
      case 'Excellent':
        return <span className="bg-emerald-100 text-emerald-800 border-emerald-200 px-2 py-0.5 rounded-full text-[10px] font-bold border">Excellent</span>;
      case 'Very Good':
        return <span className="bg-blue-100 text-blue-800 border-blue-200 px-2 py-0.5 rounded-full text-[10px] font-bold border">Very Good</span>;
      case 'Good':
        return <span className="bg-amber-100 text-amber-800 border-amber-200 px-2 py-0.5 rounded-full text-[10px] font-bold border">Good</span>;
      case 'Needs Improvement':
        return <span className="bg-orange-100 text-orange-800 border-orange-200 px-2 py-0.5 rounded-full text-[10px] font-bold border">Needs Improvement</span>;
      case 'Critical Improvement Needed':
        return <span className="bg-rose-100 text-rose-800 border-rose-200 px-2 py-0.5 rounded-full text-[10px] font-bold border">Critical Improvement Needed</span>;
      default:
        return <span className="bg-slate-100 text-slate-600 border-slate-200 px-2 py-0.5 rounded-full text-[10px] font-bold border">{level || 'Assessment Not Completed'}</span>;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Faculty Directory</h2>
          <p className="text-xs text-slate-500">
            Search, filter, and inspect faculty performance metrics, skill gaps, and professional progress
          </p>
        </div>
      </div>

      {error && <Alert type="error" message={error} />}

      {/* Search & Multi-Filter Bar */}
      <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs space-y-3">
        <form onSubmit={handleSearchSubmit} className="flex gap-2">
          <div className="relative flex-1">
            <Search className="absolute left-3.5 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              placeholder="Search faculty by name, ID, or designation..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-xl border border-slate-200 pl-10 pr-4 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>
          <button
            type="submit"
            className="rounded-xl bg-brand-600 px-4 py-2 text-xs font-bold text-white hover:bg-brand-700 transition-colors"
          >
            Search
          </button>
        </form>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
          <div>
            <label className="block text-[10px] font-bold uppercase text-slate-400 mb-1">
              Filter Department
            </label>
            <select
              value={deptFilter}
              onChange={(e) => setDeptFilter(e.target.value)}
              className="w-full rounded-xl border border-slate-200 px-3 py-1.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            >
              <option value="">All Departments</option>
              {departments.map((d) => (
                <option key={d.department_id} value={d.department_id}>{d.name}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-[10px] font-bold uppercase text-slate-400 mb-1">
              Performance Level
            </label>
            <select
              value={perfLevelFilter}
              onChange={(e) => setPerfLevelFilter(e.target.value)}
              className="w-full rounded-xl border border-slate-200 px-3 py-1.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            >
              <option value="">All Levels</option>
              <option value="Excellent">Excellent (90-100)</option>
              <option value="Very Good">Very Good (75-89)</option>
              <option value="Good">Good (60-74)</option>
              <option value="Needs Improvement">Needs Improvement (40-59)</option>
              <option value="Critical Improvement Needed">Critical Improvement Needed (&lt; 40)</option>
              <option value="Assessment Not Completed">Assessment Not Completed</option>
            </select>
          </div>

          <div>
            <label className="block text-[10px] font-bold uppercase text-slate-400 mb-1">
              Skill Gap Domain
            </label>
            <input
              type="text"
              placeholder="e.g. Machine Learning, Cloud..."
              value={skillGapFilter}
              onChange={(e) => setSkillGapFilter(e.target.value)}
              className="w-full rounded-xl border border-slate-200 px-3 py-1.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>
        </div>
      </div>

      {/* Directory Table */}
      <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
        <div className="border-b border-slate-100 px-6 py-4 bg-slate-50/50 flex items-center justify-between">
          <span className="text-xs font-bold text-slate-700">
            Total Results: {faculty.length} Faculty Members
          </span>
        </div>

        {loading ? (
          <LoadingSpinner text="Searching faculty records..." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-100 bg-slate-50 text-[11px] font-bold text-slate-500 uppercase">
                <tr>
                  <th className="px-6 py-3">Faculty Member</th>
                  <th className="px-4 py-3">Faculty ID</th>
                  <th className="px-4 py-3">Department</th>
                  <th className="px-4 py-3">Overall Score</th>
                  <th className="px-4 py-3">Performance Level</th>
                  <th className="px-4 py-3">Skill Deficits</th>
                  <th className="px-6 py-3 text-right">Audit Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {faculty.length === 0 ? (
                  <tr>
                    <td colSpan="7" className="px-6 py-8 text-center text-slate-400">
                      No faculty members matched the active search and filter criteria.
                    </td>
                  </tr>
                ) : (
                  faculty.map((f) => (
                    <tr key={f.faculty_id} className="hover:bg-slate-50/60 transition-colors">
                      <td className="px-6 py-3.5">
                        <div className="font-bold text-slate-900">{f.name}</div>
                        <div className="text-[11px] text-slate-400">{f.designation}</div>
                      </td>
                      <td className="px-4 py-3.5 font-mono text-slate-600">{f.faculty_id}</td>
                      <td className="px-4 py-3.5">{f.department_name}</td>
                      <td className="px-4 py-3.5 font-bold text-slate-800">
                        {f.latest_assessment?.overall_score || 'N/A'} {f.latest_assessment ? '/ 100' : ''}
                      </td>
                      <td className="px-4 py-3.5">
                        {f.latest_assessment
                          ? getTierBadge(f.latest_assessment.performance_level)
                          : <span className="text-slate-400">Not Assessed</span>}
                      </td>
                      <td className="px-4 py-3.5">
                        {f.skill_gaps_count > 0 ? (
                          <span className="rounded-full bg-rose-50 text-rose-700 border border-rose-200 px-2 py-0.5 text-[10px] font-bold">
                            {f.skill_gaps_count} Gaps
                          </span>
                        ) : (
                          <span className="text-emerald-600 font-semibold text-[11px]">Optimal</span>
                        )}
                      </td>
                      <td className="px-6 py-3.5 text-right">
                        <Link
                          to={`/admin/faculty/${f.faculty_id}`}
                          className="inline-flex items-center gap-1 rounded-lg bg-brand-50 px-2.5 py-1 text-[11px] font-bold text-brand-700 hover:bg-brand-100 transition-colors"
                        >
                          <Eye className="h-3.5 w-3.5" />
                          <span>Audit View</span>
                        </Link>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default FacultyList;
