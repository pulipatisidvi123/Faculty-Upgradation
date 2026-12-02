import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { reportsApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { FileText, Download, Printer, Award, CheckCircle, Shield } from 'lucide-react';

const Reports = () => {
  const { faculty } = useAuth();
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadReportSummary = async () => {
      if (!faculty?.faculty_id) return;
      try {
        setLoading(true);
        const res = await reportsApi.getFacultySummary(faculty.faculty_id);
        setSummary(res.data);
      } catch (err) {
        setError('Failed to compile report.');
      } finally {
        setLoading(false);
      }
    };
    loadReportSummary();
  }, [faculty?.faculty_id]);

  const handleDownloadCsv = () => {
    if (!faculty?.faculty_id) return;
    window.location.href = reportsApi.getFacultyCsvUrl(faculty.faculty_id);
  };

  const handlePrint = () => {
    window.print();
  };

  if (loading) return <LoadingSpinner text="Generating faculty development portfolio..." />;

  const p = summary?.latest_assessment;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 print:hidden">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Faculty Development Report</h2>
          <p className="text-xs text-slate-500">
            Official performance summary, skill gap diagnostics, and achievements report
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleDownloadCsv}
            className="flex items-center gap-1.5 rounded-xl bg-white border border-slate-200 px-3.5 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50 shadow-xs transition-colors"
          >
            <Download className="h-4 w-4" />
            <span>Export CSV</span>
          </button>
          <button
            onClick={handlePrint}
            className="flex items-center gap-1.5 rounded-xl bg-brand-600 px-4 py-2 text-xs font-bold text-white hover:bg-brand-700 shadow-md transition-colors"
          >
            <Printer className="h-4 w-4" />
            <span>Print Report</span>
          </button>
        </div>
      </div>

      {error && <Alert type="error" message={error} />}

      {/* Printable Report Canvas */}
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm print:border-none print:shadow-none space-y-6">
        {/* University Header */}
        <div className="border-b border-slate-200 pb-6 flex items-center justify-between">
          <div className="space-y-1">
            <h1 className="text-xl font-black text-slate-900 tracking-tight">
              UNIVERSITY FACULTY PERFORMANCE & DEVELOPMENT REPORT
            </h1>
            <p className="text-xs text-slate-500">
              PRJ_131 Integrated Capacity Building and Performance Tracking Tool
            </p>
          </div>
          <div className="text-right text-[11px] text-slate-400">
            <p>Report Date: {new Date().toLocaleDateString()}</p>
            <p>Academic Cycle: 2025–2026</p>
          </div>
        </div>

        {/* Profile Snapshot */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 p-4 rounded-xl bg-slate-50 border border-slate-100 text-xs">
          <div>
            <span className="text-slate-400 font-semibold block uppercase text-[10px]">Faculty Member</span>
            <span className="font-bold text-slate-800 text-sm">{summary?.faculty.name}</span>
          </div>
          <div>
            <span className="text-slate-400 font-semibold block uppercase text-[10px]">Faculty ID</span>
            <span className="font-bold text-slate-800 text-sm">{summary?.faculty.faculty_id}</span>
          </div>
          <div>
            <span className="text-slate-400 font-semibold block uppercase text-[10px]">Department</span>
            <span className="font-bold text-slate-800 text-sm">{summary?.faculty.department_name}</span>
          </div>
          <div>
            <span className="text-slate-400 font-semibold block uppercase text-[10px]">Designation</span>
            <span className="font-bold text-slate-800 text-sm">{summary?.faculty.designation}</span>
          </div>
        </div>

        {/* Assessment Evaluation Table */}
        <div className="space-y-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
            1. Current Performance Assessment Summary
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border border-slate-200 rounded-xl overflow-hidden">
              <thead className="bg-slate-100 text-[11px] font-bold text-slate-600">
                <tr>
                  <th className="p-3">Evaluation Component</th>
                  <th className="p-3">Weightage</th>
                  <th className="p-3">Component Score</th>
                  <th className="p-3">Weighted Contribution</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                <tr>
                  <td className="p-3 font-semibold">Teaching Performance</td>
                  <td className="p-3">40%</td>
                  <td className="p-3">{p?.teaching_score || 0} / 100</td>
                  <td className="p-3 font-bold">{((p?.teaching_score || 0) * 0.4).toFixed(2)} pts</td>
                </tr>
                <tr>
                  <td className="p-3 font-semibold">Research Contributions</td>
                  <td className="p-3">30%</td>
                  <td className="p-3">{p?.research_score || 0} / 100</td>
                  <td className="p-3 font-bold">{((p?.research_score || 0) * 0.3).toFixed(2)} pts</td>
                </tr>
                <tr>
                  <td className="p-3 font-semibold">Training & Capacity Building</td>
                  <td className="p-3">20%</td>
                  <td className="p-3">{p?.training_score || 0} / 100</td>
                  <td className="p-3 font-bold">{((p?.training_score || 0) * 0.2).toFixed(2)} pts</td>
                </tr>
                <tr>
                  <td className="p-3 font-semibold">Institutional & Academic Activities</td>
                  <td className="p-3">10%</td>
                  <td className="p-3">{p?.activity_score || 0} / 100</td>
                  <td className="p-3 font-bold">{((p?.activity_score || 0) * 0.1).toFixed(2)} pts</td>
                </tr>
                <tr className="bg-brand-50/50 font-black text-slate-900">
                  <td className="p-3">OVERALL PERFORMANCE SCORE</td>
                  <td className="p-3">100%</td>
                  <td className="p-3 text-brand-700 text-sm" colSpan="2">
                    {p?.overall_score || 0} / 100 ({p?.performance_level || 'Not Assessed'})
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        {/* Diagnostic Skill Gaps */}
        <div className="space-y-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
            2. Identified Skill Gaps & Development Interventions
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border border-slate-200 rounded-xl overflow-hidden">
              <thead className="bg-slate-100 text-[11px] font-bold text-slate-600">
                <tr>
                  <th className="p-3">Deficit Domain</th>
                  <th className="p-3">Category</th>
                  <th className="p-3">Current Level</th>
                  <th className="p-3">Benchmark</th>
                  <th className="p-3">Priority Level</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {summary?.skill_gaps.length === 0 ? (
                  <tr>
                    <td colSpan="5" className="p-3 text-center text-slate-400">
                      No skill gaps below benchmark.
                    </td>
                  </tr>
                ) : (
                  summary?.skill_gaps.map((g) => (
                    <tr key={g.skill_id}>
                      <td className="p-3 font-bold text-slate-800">{g.skill_name}</td>
                      <td className="p-3">{g.category}</td>
                      <td className="p-3 font-semibold text-rose-600">{g.current_level} / 100</td>
                      <td className="p-3">75.0 / 100</td>
                      <td className="p-3 font-bold">{g.priority}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Completed Capacity Building */}
        <div className="space-y-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
            3. Capacity Building Programs Completed
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border border-slate-200 rounded-xl overflow-hidden">
              <thead className="bg-slate-100 text-[11px] font-bold text-slate-600">
                <tr>
                  <th className="p-3">Course / FDP Title</th>
                  <th className="p-3">Provider</th>
                  <th className="p-3">Duration</th>
                  <th className="p-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {summary?.trainings.length === 0 ? (
                  <tr>
                    <td colSpan="4" className="p-3 text-center text-slate-400">
                      No training records completed.
                    </td>
                  </tr>
                ) : (
                  summary?.trainings.map((t) => (
                    <tr key={t.id}>
                      <td className="p-3 font-bold text-slate-800">{t.title}</td>
                      <td className="p-3">{t.provider}</td>
                      <td className="p-3">{t.duration_hours} Hours</td>
                      <td className="p-3 font-semibold text-emerald-700">{t.completion_status}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Footer Signatures */}
        <div className="pt-12 grid grid-cols-3 gap-8 text-center text-xs text-slate-500 border-t border-slate-200 mt-8">
          <div>
            <div className="border-b border-slate-300 pb-8 mb-2"></div>
            <p className="font-bold text-slate-800">Faculty Signature</p>
          </div>
          <div>
            <div className="border-b border-slate-300 pb-8 mb-2"></div>
            <p className="font-bold text-slate-800">Head of Department (HOD)</p>
          </div>
          <div>
            <div className="border-b border-slate-300 pb-8 mb-2"></div>
            <p className="font-bold text-slate-800">Dean / IQAC Director</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Reports;
