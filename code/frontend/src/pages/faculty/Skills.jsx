import React, { useState, useEffect } from 'react';
import { skillsApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import Modal from '../../components/Modal';
import { Sliders, Plus, AlertTriangle, CheckCircle2, ChevronDown } from 'lucide-react';

const FacultySkills = () => {
  const [mySkills, setMySkills] = useState([]);
  const [allSkills, setAllSkills] = useState([]);
  const [categories, setCategories] = useState([]);
  const [gaps, setGaps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [savingId, setSavingId] = useState(null);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);

  const [selectedCategory, setSelectedCategory] = useState('All');

  const [newSkillData, setNewSkillData] = useState({
    skill_id: '',
    skill_name: '',
    category: 'Programming',
    level: 50,
  });

  const loadSkillsData = async () => {
    try {
      setLoading(true);
      const [myRes, allRes, gapsRes] = await Promise.all([
        skillsApi.getMySkills(),
        skillsApi.getAllSkills(),
        skillsApi.getSkillGaps(),
      ]);
      setMySkills(myRes.data);
      setAllSkills(allRes.data.skills || []);
      setCategories(allRes.data.categories || []);
      setGaps(gapsRes.data.gaps || []);
    } catch (err) {
      setError('Failed to load skills and gap analytics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSkillsData();
  }, []);

  const handleLevelChange = async (id, newLevel) => {
    setSavingId(id);
    try {
      await skillsApi.updateSkillLevel(id, { level: newLevel });
      // Update local state smoothly
      setMySkills((prev) =>
        prev.map((s) => (s.id === id ? { ...s, level: newLevel, is_gap: newLevel < 60 } : s))
      );
      // Refresh gaps
      const gapsRes = await skillsApi.getSkillGaps();
      setGaps(gapsRes.data.gaps || []);
    } catch (err) {
      setError('Failed to update skill level.');
    } finally {
      setSavingId(null);
    }
  };

  const handleAddSkill = async (e) => {
    e.preventDefault();
    try {
      await skillsApi.addSkill(newSkillData);
      setMessage('Skill added successfully!');
      setIsAddModalOpen(false);
      setNewSkillData({ skill_id: '', skill_name: '', category: 'Programming', level: 50 });
      loadSkillsData();
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to add skill.');
    }
  };

  if (loading) return <LoadingSpinner text="Analyzing skills and gap detection engine..." />;

  const filteredSkills = selectedCategory === 'All'
    ? mySkills
    : mySkills.filter((s) => s.category === selectedCategory);

  const getClassificationBadge = (level) => {
    if (level >= 90) return <span className="bg-purple-100 text-purple-800 border-purple-200 px-2 py-0.5 rounded text-[10px] font-bold border">Expert</span>;
    if (level >= 75) return <span className="bg-emerald-100 text-emerald-800 border-emerald-200 px-2 py-0.5 rounded text-[10px] font-bold border">Advanced</span>;
    if (level >= 60) return <span className="bg-blue-100 text-blue-800 border-blue-200 px-2 py-0.5 rounded text-[10px] font-bold border">Intermediate</span>;
    if (level >= 40) return <span className="bg-amber-100 text-amber-800 border-amber-200 px-2 py-0.5 rounded text-[10px] font-bold border">Basic</span>;
    return <span className="bg-rose-100 text-rose-800 border-rose-200 px-2 py-0.5 rounded text-[10px] font-bold border">Beginner</span>;
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Skills & Gap Diagnostics</h2>
          <p className="text-xs text-slate-500">
            Manage your proficiencies across 12 standard domains and track diagnostic skill gaps
          </p>
        </div>
        <button
          onClick={() => setIsAddModalOpen(true)}
          className="flex items-center gap-2 rounded-xl bg-brand-600 px-4 py-2.5 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors"
        >
          <Plus className="h-4 w-4" />
          <span>Add New Skill</span>
        </button>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Prioritized Skill Gaps Banner */}
      {gaps.length > 0 && (
        <div className="rounded-2xl border border-rose-200 bg-rose-50/40 p-5 shadow-xs space-y-3">
          <div className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-rose-600" />
            <h3 className="text-sm font-bold text-rose-900">
              Diagnostic Intervention Required ({gaps.length} Skill Deficits Detected)
            </h3>
          </div>
          <p className="text-xs text-rose-700">
            Skills with proficiency below 60/100 are automatically prioritized for developmental course recommendations.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 pt-1">
            {gaps.map((gap) => (
              <div key={gap.skill_id} className="rounded-xl border border-rose-100 bg-white p-3.5 shadow-2xs space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-800">{gap.skill_name}</span>
                  <span
                    className={`text-[9px] font-extrabold px-2 py-0.5 rounded-full border ${
                      gap.priority === 'HIGH PRIORITY'
                        ? 'bg-rose-100 text-rose-700 border-rose-200'
                        : gap.priority === 'MEDIUM PRIORITY'
                        ? 'bg-amber-100 text-amber-700 border-amber-200'
                        : 'bg-blue-100 text-blue-700 border-blue-200'
                    }`}
                  >
                    {gap.priority}
                  </span>
                </div>
                <div className="text-[11px] text-slate-500">
                  Current: <strong className="text-rose-600">{gap.current_level}/100</strong> • Deficit: -{gap.deficit} pts
                </div>
                <p className="text-[10px] text-slate-400 italic line-clamp-1">{gap.rationale}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Category Filter Pills */}
      <div className="flex items-center gap-2 overflow-x-auto pb-2">
        <button
          onClick={() => setSelectedCategory('All')}
          className={`rounded-xl px-3.5 py-1.5 text-xs font-bold transition-all shrink-0 ${
            selectedCategory === 'All'
              ? 'bg-slate-800 text-white shadow-xs'
              : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
          }`}
        >
          All Skills ({mySkills.length})
        </button>
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold transition-all shrink-0 ${
              selectedCategory === cat
                ? 'bg-brand-600 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-100'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Skills Sliders Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filteredSkills.map((s) => (
          <div
            key={s.id}
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3"
          >
            <div className="flex items-center justify-between">
              <div>
                <h4 className="text-xs font-bold text-slate-800">{s.skill_name}</h4>
                <p className="text-[10px] text-slate-400 mt-0.5">{s.category}</p>
              </div>
              <div className="flex items-center gap-2">
                {getClassificationBadge(s.level)}
                <span className="text-xs font-black text-slate-800 w-12 text-right">
                  {Math.round(s.level)} / 100
                </span>
              </div>
            </div>

            <div>
              <input
                type="range"
                min="0"
                max="100"
                value={s.level}
                onChange={(e) => handleLevelChange(s.id, parseFloat(e.target.value))}
                className="w-full accent-brand-600 cursor-pointer"
              />
              <div className="flex justify-between text-[10px] text-slate-400 mt-1">
                <span>0 Beginner</span>
                <span>40 Basic</span>
                <span>60 Intermediate</span>
                <span>75 Advanced</span>
                <span>90 Expert</span>
              </div>
            </div>

            {s.is_gap && (
              <p className="text-[10px] text-rose-600 font-semibold flex items-center gap-1 bg-rose-50 p-1.5 rounded-lg border border-rose-100">
                <AlertTriangle className="h-3 w-3 shrink-0" />
                Below competency benchmark (&lt; 60/100). Recommended courses available.
              </p>
            )}
          </div>
        ))}
      </div>

      {/* Modal to Add a Skill */}
      <Modal
        isOpen={isAddModalOpen}
        onClose={() => setIsAddModalOpen(false)}
        title="Add or Update Skill Proficiency"
      >
        <form onSubmit={handleAddSkill} className="space-y-4 text-xs">
          <div>
            <label className="block font-bold text-slate-700 mb-1">Select from Repository</label>
            <select
              value={newSkillData.skill_id}
              onChange={(e) => setNewSkillData({ ...newSkillData, skill_id: e.target.value, skill_name: '' })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            >
              <option value="">-- Choose existing standard skill --</option>
              {allSkills.map((sk) => (
                <option key={sk.id} value={sk.id}>
                  {sk.name} ({sk.category})
                </option>
              ))}
            </select>
          </div>

          <div className="text-center font-bold text-slate-400">- OR -</div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">Custom Skill Name</label>
            <input
              type="text"
              placeholder="e.g., Quantum Computing"
              value={newSkillData.skill_name}
              onChange={(e) => setNewSkillData({ ...newSkillData, skill_name: e.target.value, skill_id: '' })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">Domain Category</label>
            <select
              value={newSkillData.category}
              onChange={(e) => setNewSkillData({ ...newSkillData, category: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            >
              {categories.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">
              Current Proficiency Level: {newSkillData.level}/100
            </label>
            <input
              type="range"
              min="0"
              max="100"
              value={newSkillData.level}
              onChange={(e) => setNewSkillData({ ...newSkillData, level: parseFloat(e.target.value) })}
              className="w-full accent-brand-600 cursor-pointer"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setIsAddModalOpen(false)}
              className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-xs font-bold text-white bg-brand-600 hover:bg-brand-700 rounded-xl shadow-md"
            >
              Save Skill
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

export default FacultySkills;
