import React from 'react';
import { reportsApi } from '../../api';
import { FileText, Download, ShieldCheck, Database } from 'lucide-react';

const ReportsManagement = () => {
  const handleDownloadOverviewCsv = () => {
    window.location.href = reportsApi.getAdminCsvUrl();
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">University Reports & Data Exports</h2>
        <p className="text-xs text-slate-500">
          Export institutional datasets for accreditation (NAAC/NBA), audit reporting, and annual performance appraisals
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs flex flex-col justify-between space-y-4">
          <div className="space-y-2">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-50 text-brand-600 border border-brand-100 mb-2">
              <FileText className="h-6 w-6" />
            </div>
            <h3 className="text-base font-bold text-slate-800">
              Institutional Faculty Performance Overview (CSV)
            </h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Comprehensive university export containing all faculty members, overall scores, performance classifications, category breakdowns (Teaching, Research, Training, Activities), total points, and earned badges.
            </p>
          </div>

          <button
            onClick={handleDownloadOverviewCsv}
            className="flex items-center justify-center gap-2 rounded-xl bg-brand-600 px-5 py-2.5 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors"
          >
            <Download className="h-4 w-4" />
            <span>Download University Dataset (CSV)</span>
          </button>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs flex flex-col justify-between space-y-4">
          <div className="space-y-2">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-600 border border-emerald-100 mb-2">
              <ShieldCheck className="h-6 w-6" />
            </div>
            <h3 className="text-base font-bold text-slate-800">
              Accreditation Compliance & Skill Gap Report
            </h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Provides aggregated diagnostic reports for Outcome-Based Education (OBE) committees, NAAC Criteria 2 (Teaching-Learning), Criteria 3 (Research & Innovations), and Criteria 6 (Faculty Empowerment Strategies).
            </p>
          </div>

          <button
            onClick={handleDownloadOverviewCsv}
            className="flex items-center justify-center gap-2 rounded-xl bg-slate-800 px-5 py-2.5 text-xs font-bold text-white shadow-md hover:bg-slate-900 transition-colors"
          >
            <Download className="h-4 w-4" />
            <span>Export Criteria Metrics (CSV)</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default ReportsManagement;
