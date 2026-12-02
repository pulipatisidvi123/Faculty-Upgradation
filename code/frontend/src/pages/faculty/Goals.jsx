import React, { useState, useEffect } from 'react';
import { goalsApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import Modal from '../../components/Modal';
import { Target, Plus, CheckCircle, Clock, Trash2, Sliders } from 'lucide-react';

const Goals = () => {
  const [goals, setGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  // New Goal Modal
  const [isNewGoalModalOpen, setIsNewGoalModalOpen] = useState(false);
  const [goalData, setGoalData] = useState({
    title: '',
    description: '',
    category: 'Research',
    goal_type: 'Semester',
    target_metric: '',
    deadline: '',
  });

  // Progress Update Modal
  const [selectedGoal, setSelectedGoal] = useState(null);
  const [progressVal, setProgressVal] = useState(0);

  const fetchGoals = async () => {
    try {
      setLoading(true);
      const res = await goalsApi.getGoals();
      setGoals(res.data);
    } catch (err) {
      setError('Failed to load goals.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGoals();
  }, []);

  const handleCreateGoal = async (e) => {
    e.preventDefault();
    try {
      await goalsApi.createGoal(goalData);
      setMessage('Goal created successfully!');
      setIsNewGoalModalOpen(false);
      setGoalData({
        title: '',
        description: '',
        category: 'Research',
        goal_type: 'Semester',
        target_metric: '',
        deadline: '',
      });
      fetchGoals();
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to create goal.');
    }
  };

  const handleUpdateProgress = async (e) => {
    e.preventDefault();
    if (!selectedGoal) return;

    try {
      await goalsApi.updateGoal(selectedGoal.id, { progress: progressVal });
      setMessage(progressVal >= 100 ? '🎉 Goal achieved! +75 points awarded!' : 'Progress updated successfully!');
      setSelectedGoal(null);
      fetchGoals();
      setTimeout(() => setMessage(''), 4000);
    } catch (err) {
      setError('Failed to update progress.');
    }
  };

  const handleDeleteGoal = async (id) => {
    if (!window.confirm('Are you sure you want to delete this goal?')) return;
    try {
      await goalsApi.deleteGoal(id);
      setGoals((prev) => prev.filter((g) => g.id !== id));
      setMessage('Goal deleted.');
      setTimeout(() => setMessage(''), 2500);
    } catch (err) {
      setError('Failed to delete goal.');
    }
  };

  if (loading) return <LoadingSpinner text="Loading career goals..." />;

  const completedCount = goals.filter((g) => g.status === 'Completed').length;
  const inProgressCount = goals.filter((g) => g.status === 'In Progress').length;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Faculty Development Goals</h2>
          <p className="text-xs text-slate-500">
            Set and track short-term, semester, and annual professional milestones (+75 points per completion)
          </p>
        </div>
        <button
          onClick={() => setIsNewGoalModalOpen(true)}
          className="flex items-center gap-2 rounded-xl bg-brand-600 px-4 py-2.5 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors"
        >
          <Plus className="h-4 w-4" />
          <span>Create New Goal</span>
        </button>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-[11px] font-semibold text-slate-400 uppercase">Active Goals</p>
          <p className="text-2xl font-bold text-slate-800 mt-1">{inProgressCount}</p>
          <p className="text-[10px] text-blue-600 mt-0.5">In progress</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-[11px] font-semibold text-slate-400 uppercase">Goals Completed</p>
          <p className="text-2xl font-bold text-emerald-600 mt-1">{completedCount}</p>
          <p className="text-[10px] text-emerald-600 mt-0.5">Milestones achieved</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-[11px] font-semibold text-slate-400 uppercase">Completion Rate</p>
          <p className="text-2xl font-bold text-slate-800 mt-1">
            {goals.length ? Math.round((completedCount / goals.length) * 100) : 0}%
          </p>
          <p className="text-[10px] text-slate-400 mt-0.5">Across all categories</p>
        </div>
      </div>

      {/* Goals List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {goals.length === 0 ? (
          <div className="col-span-2 rounded-2xl border border-slate-200 bg-white p-12 text-center text-xs text-slate-400">
            No goals created yet. Set up your semester milestones to stay on track.
          </div>
        ) : (
          goals.map((goal) => (
            <div
              key={goal.id}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3 flex flex-col justify-between"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="rounded-full bg-slate-100 text-slate-700 px-2.5 py-0.5 text-[10px] font-bold">
                      {goal.category}
                    </span>
                    <span className="text-[10px] text-slate-400 font-semibold">
                      {goal.goal_type}
                    </span>
                  </div>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
                      goal.status === 'Completed'
                        ? 'bg-emerald-100 text-emerald-800'
                        : goal.status === 'Overdue'
                        ? 'bg-rose-100 text-rose-800'
                        : 'bg-blue-100 text-blue-800'
                    }`}
                  >
                    {goal.status}
                  </span>
                </div>

                <h4 className="text-sm font-bold text-slate-800">{goal.title}</h4>
                {goal.description && (
                  <p className="text-xs text-slate-500 leading-relaxed">{goal.description}</p>
                )}

                <div className="flex items-center justify-between text-[11px] text-slate-500 pt-2">
                  <span>Deadline: <strong>{goal.deadline}</strong></span>
                  <span className="font-bold text-slate-800">{goal.progress}%</span>
                </div>

                <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-300 ${
                      goal.progress >= 100 ? 'bg-emerald-500' : 'bg-brand-500'
                    }`}
                    style={{ width: `${goal.progress}%` }}
                  />
                </div>
              </div>

              <div className="flex items-center justify-between border-t border-slate-100 pt-3">
                <button
                  onClick={() => {
                    setSelectedGoal(goal);
                    setProgressVal(goal.progress);
                  }}
                  className="rounded-lg bg-slate-50 border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 transition-colors"
                >
                  Update Progress
                </button>
                <button
                  onClick={() => handleDeleteGoal(goal.id)}
                  className="p-1.5 text-slate-400 hover:text-rose-600 rounded-lg transition-colors"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Modal: New Goal */}
      <Modal
        isOpen={isNewGoalModalOpen}
        onClose={() => setIsNewGoalModalOpen(false)}
        title="Create Professional Development Goal"
      >
        <form onSubmit={handleCreateGoal} className="space-y-4 text-xs">
          <div>
            <label className="block font-bold text-slate-700 mb-1">Goal Title</label>
            <input
              type="text"
              required
              placeholder="e.g., Publish 1 Scopus Paper on Edge AI"
              value={goalData.title}
              onChange={(e) => setGoalData({ ...goalData, title: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Category</label>
              <select
                value={goalData.category}
                onChange={(e) => setGoalData({ ...goalData, category: e.target.value })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              >
                <option value="Research">Research & Publications</option>
                <option value="Teaching">Teaching & Pedagogy</option>
                <option value="Training">Training & Certifications</option>
                <option value="Academic">Institutional Contribution</option>
              </select>
            </div>

            <div>
              <label className="block font-bold text-slate-700 mb-1">Horizon</label>
              <select
                value={goalData.goal_type}
                onChange={(e) => setGoalData({ ...goalData, goal_type: e.target.value })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              >
                <option value="Short-term">Short-term (1-2 months)</option>
                <option value="Semester">Semester</option>
                <option value="Annual">Annual</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">Target Deadline</label>
            <input
              type="date"
              required
              value={goalData.deadline}
              onChange={(e) => setGoalData({ ...goalData, deadline: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">Description / Plan</label>
            <textarea
              rows="3"
              placeholder="Outline specific steps to complete this goal..."
              value={goalData.description}
              onChange={(e) => setGoalData({ ...goalData, description: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setIsNewGoalModalOpen(false)}
              className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-xs font-bold text-white bg-brand-600 hover:bg-brand-700 rounded-xl shadow-md"
            >
              Create Goal
            </button>
          </div>
        </form>
      </Modal>

      {/* Modal: Update Progress Slider */}
      <Modal
        isOpen={!!selectedGoal}
        onClose={() => setSelectedGoal(null)}
        title={`Update Progress: ${selectedGoal?.title}`}
      >
        <form onSubmit={handleUpdateProgress} className="space-y-4 text-xs">
          <div>
            <label className="block font-bold text-slate-700 mb-1">
              Progress Percentage: {progressVal}%
            </label>
            <input
              type="range"
              min="0"
              max="100"
              value={progressVal}
              onChange={(e) => setProgressVal(parseFloat(e.target.value))}
              className="w-full accent-brand-600 cursor-pointer"
            />
          </div>

          {progressVal >= 100 && (
            <p className="text-xs text-emerald-700 font-bold bg-emerald-50 p-2.5 rounded-xl border border-emerald-200">
              🌟 Setting progress to 100% will mark the goal as Completed and immediately credit +75 points!
            </p>
          )}

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setSelectedGoal(null)}
              className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-xs font-bold text-white bg-brand-600 hover:bg-brand-700 rounded-xl shadow-md"
            >
              Save Progress
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

export default Goals;
