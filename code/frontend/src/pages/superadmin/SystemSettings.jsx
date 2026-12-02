import React, { useState, useEffect } from 'react';
import { adminApi, superadminApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { Settings, Shield, Clock, Search } from 'lucide-react';

const SystemSettings = () => {
  const [logs, setLogs] = useState([]);
  const [settings, setSettings] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadSystemData = async () => {
      try {
        setLoading(true);
        const [logRes, setRes] = await Promise.all([
          adminApi.getAuditLogs(),
          superadminApi.getSettings(),
        ]);
        setLogs(logRes.data || []);
        setSettings(setRes.data || {});
      } catch (err) {
        setError('Failed to load system settings and audit logs.');
      } finally {
        setLoading(false);
      }
    };
    loadSystemData();
  }, []);

  if (loading) return <LoadingSpinner text="Fetching security audit logs..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">System Settings & Security Audit Logs</h2>
        <p className="text-xs text-slate-500">
          Immutable audit trail recording security events, authentication attempts, score adjustments, and user actions
        </p>
      </div>

      {error && <Alert type="error" message={error} />}

      {/* Audit Log Table */}
      <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
        <div className="border-b border-slate-100 px-6 py-4 bg-slate-50/50 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Shield className="h-4 w-4 text-purple-600" />
            <h3 className="text-sm font-bold text-slate-800">Security & Operational Audit Logs</h3>
          </div>
          <span className="text-xs text-slate-400">Latest {logs.length} events recorded</span>
        </div>

        <div className="overflow-x-auto max-h-[600px] overflow-y-auto">
          <table className="w-full text-left text-xs">
            <thead className="sticky top-0 border-b border-slate-100 bg-slate-50 text-[11px] font-bold text-slate-500 uppercase">
              <tr>
                <th className="px-6 py-3">Timestamp (UTC)</th>
                <th className="px-4 py-3">User</th>
                <th className="px-4 py-3">Action Event</th>
                <th className="px-4 py-3">IP Address</th>
                <th className="px-6 py-3">Event Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {logs.map((log) => (
                <tr key={log.id} className="hover:bg-slate-50/60 transition-colors">
                  <td className="px-6 py-3 font-mono text-slate-500 text-[11px]">
                    {log.timestamp?.replace('T', ' ').slice(0, 19)}
                  </td>
                  <td className="px-4 py-3 font-semibold text-slate-800">{log.user_name}</td>
                  <td className="px-4 py-3">
                    <span className="rounded bg-slate-100 font-mono text-[10px] font-bold px-2 py-0.5 text-slate-700">
                      {log.action}
                    </span>
                  </td>
                  <td className="px-4 py-3 font-mono text-[11px] text-slate-400">
                    {log.ip_address || '127.0.0.1'}
                  </td>
                  <td className="px-6 py-3 text-slate-600 leading-relaxed">{log.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default SystemSettings;
