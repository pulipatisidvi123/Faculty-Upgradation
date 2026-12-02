import React, { useState, useEffect } from 'react';
import { capacityApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import Modal from '../../components/Modal';
import { GraduationCap, Plus, CheckCircle, Clock, Award, ExternalLink } from 'lucide-react';

const CapacityBuilding = () => {
  const [trainings, setTrainings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  // External Training Modal
  const [isRecordModalOpen, setIsRecordModalOpen] = useState(false);
  const [externalData, setExternalData] = useState({
    title: '',
    provider: '',
    category: 'FDP',
    duration_hours: 20,
    completion_status: 'Completed',
    score: 85,
  });

  // Update Progress Modal
  const [selectedTraining, setSelectedTraining] = useState(null);
  const [progressScore, setProgressScore] = useState(85);
  const [progressStatus, setProgressStatus] = useState('Completed');

  const fetchTrainings = async () => {
    try {
      setLoading(true);
      const res = await capacityApi.getMyTraining();
      setTrainings(res.data);
    } catch (err) {
      setError('Failed to load training programs.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTrainings();
  }, []);

  const handleRecordExternal = async (e) => {
    e.preventDefault();
    try {
      await capacityApi.recordExternal(externalData);
      setMessage('External training program recorded successfully!');
      setIsRecordModalOpen(false);
      fetchTrainings();
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to record external program.');
    }
  };

  const handleUpdateProgress = async (e) => {
    e.preventDefault();
    if (!selectedTraining) return;

    try {
      await capacityApi.updateProgress({
        training_id: selectedTraining.id,
        completion_status: progressStatus,
        score: progressScore,
      });
      setMessage('Training progress updated!');
      setSelectedTraining(null);
      fetchTrainings();
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError('Failed to update progress.');
    }
  };

  if (loading) return <LoadingSpinner text="Fetching training portfolio..." />;

  const completed = trainings.filter((t) => t.completion_status === 'Completed');
  const inProgress = trainings.filter((t) => t.completion_status !== 'Completed');

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Capacity Building & Upskilling</h2>
          <p className="text-xs text-slate-500">
            Track enrolled coursework, record external FDPs, workshops, and verify completed certifications
          </p>
        </div>
        <button
          onClick={() => setIsRecordModalOpen(true)}
          className="flex items-center gap-2 rounded-xl bg-brand-600 px-4 py-2.5 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors"
        >
          <Plus className="h-4 w-4" />
          <span>Record Workshop / FDP</span>
        </button>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Overview Metric Row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-[11px] font-semibold text-slate-400 uppercase">Total Completed</p>
          <p className="text-2xl font-bold text-slate-800 mt-1">{completed.length}</p>
          <p className="text-[10px] text-emerald-600 mt-0.5">Programs & Certifications</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-[11px] font-semibold text-slate-400 uppercase">In Progress</p>
          <p className="text-2xl font-bold text-brand-700 mt-1">{inProgress.length}</p>
          <p className="text-[10px] text-brand-600 mt-0.5">Active modules</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-[11px] font-semibold text-slate-400 uppercase">Total Training Hours</p>
          <p className="text-2xl font-bold text-slate-800 mt-1">
            {completed.reduce((acc, t) => acc + (t.duration_hours || 0), 0)} hrs
          </p>
          <p className="text-[10px] text-slate-500 mt-0.5">Continuing education</p>
        </div>
      </div>

      {/* Active Trainings Table */}
      <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
        <div className="border-b border-slate-200 px-6 py-4 bg-slate-50/50">
          <h3 className="text-sm font-bold text-slate-800">My Training & Capacity Records</h3>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-100 bg-slate-50 text-[11px] font-bold text-slate-500 uppercase">
              <tr>
                <th className="px-6 py-3">Program Title</th>
                <th className="px-4 py-3">Provider</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3">Duration</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Score</th>
                <th className="px-6 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {trainings.length === 0 ? (
                <tr>
                  <td colSpan="7" className="px-6 py-8 text-center text-slate-400">
                    No capacity building programs recorded yet. Enroll from the course catalog or record external programs.
                  </td>
                </tr>
              ) : (
                trainings.map((tr) => (
                  <tr key={tr.id} className="hover:bg-slate-50/60 transition-colors">
                    <td className="px-6 py-3.5 font-bold text-slate-800">{tr.title}</td>
                    <td className="px-4 py-3.5">{tr.provider}</td>
                    <td className="px-4 py-3.5">
                      <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-700">
                        {tr.category}
                      </span>
                    </td>
                    <td className="px-4 py-3.5">{tr.duration_hours} Hours</td>
                    <td className="px-4 py-3.5">
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
                          tr.completion_status === 'Completed'
                            ? 'bg-emerald-100 text-emerald-800'
                            : 'bg-blue-100 text-blue-800'
                        }`}
                      >
                        {tr.completion_status}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 font-semibold">
                      {tr.score > 0 ? `${tr.score} / 100` : '-'}
                    </td>
                    <td className="px-6 py-3.5 text-right">
                      {tr.completion_status !== 'Completed' && (
                        <button
                          onClick={() => {
                            setSelectedTraining(tr);
                            setProgressScore(tr.score || 85);
                          }}
                          className="rounded-lg bg-brand-50 px-2.5 py-1 text-[11px] font-bold text-brand-700 hover:bg-brand-100 transition-colors"
                        >
                          Update Progress
                        </button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal: Record External Program */}
      <Modal
        isOpen={isRecordModalOpen}
        onClose={() => setIsRecordModalOpen(false)}
        title="Record External FDP, Workshop or Certification"
      >
        <form onSubmit={handleRecordExternal} className="space-y-4 text-xs">
          <div>
            <label className="block font-bold text-slate-700 mb-1">Program Title</label>
            <input
              type="text"
              required
              placeholder="e.g., FDP on Generative AI in Higher Education"
              value={externalData.title}
              onChange={(e) => setExternalData({ ...externalData, title: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Host / Provider</label>
              <input
                type="text"
                required
                placeholder="e.g., IIT Bombay / NPTEL"
                value={externalData.provider}
                onChange={(e) => setExternalData({ ...externalData, provider: e.target.value })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-slate-700 mb-1">Category</label>
              <select
                value={externalData.category}
                onChange={(e) => setExternalData({ ...externalData, category: e.target.value })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              >
                <option value="FDP">Faculty Development Program (FDP)</option>
                <option value="Workshop">Technical Workshop</option>
                <option value="Certification">Professional Certification</option>
                <option value="Conference">Academic Conference</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Duration (Hours)</label>
              <input
                type="number"
                min="1"
                value={externalData.duration_hours}
                onChange={(e) => setExternalData({ ...externalData, duration_hours: parseFloat(e.target.value) || 0 })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-slate-700 mb-1">Evaluation Score (0–100)</label>
              <input
                type="number"
                min="0"
                max="100"
                value={externalData.score}
                onChange={(e) => setExternalData({ ...externalData, score: parseFloat(e.target.value) || 0 })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setIsRecordModalOpen(false)}
              className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-xs font-bold text-white bg-brand-600 hover:bg-brand-700 rounded-xl shadow-md"
            >
              Save Record
            </button>
          </div>
        </form>
      </Modal>

      {/* Modal: Update Training Progress */}
      <Modal
        isOpen={!!selectedTraining}
        onClose={() => setSelectedTraining(null)}
        title={`Update: ${selectedTraining?.title}`}
      >
        <form onSubmit={handleUpdateProgress} className="space-y-4 text-xs">
          <div>
            <label className="block font-bold text-slate-700 mb-1">Completion Status</label>
            <select
              value={progressStatus}
              onChange={(e) => setProgressStatus(e.target.value)}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            >
              <option value="In Progress">In Progress</option>
              <option value="Completed">Completed (Awards Points & Updates Skills)</option>
            </select>
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">Course Score / Grade (0–100)</label>
            <input
              type="number"
              min="0"
              max="100"
              value={progressScore}
              onChange={(e) => setProgressScore(parseFloat(e.target.value) || 0)}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setSelectedTraining(null)}
              className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-xs font-bold text-white bg-brand-600 hover:bg-brand-700 rounded-xl shadow-md"
            >
              Update Status
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

export default CapacityBuilding;
