import React, { useState, useEffect } from 'react';
import { skillsApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { Sliders, Search } from 'lucide-react';

const SkillsManagement = () => {
  const [skills, setSkills] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCat, setSelectedCat] = useState('All');
  const [error, setError] = useState('');

  useEffect(() => {
    const loadSkills = async () => {
      try {
        setLoading(true);
        const res = await skillsApi.getAllSkills();
        setSkills(res.data.skills || []);
        setCategories(res.data.categories || []);
      } catch (err) {
        setError('Failed to load skills taxonomy.');
      } finally {
        setLoading(false);
      }
    };
    loadSkills();
  }, []);

  if (loading) return <LoadingSpinner text="Loading skills taxonomy..." />;

  const filtered = selectedCat === 'All'
    ? skills
    : skills.filter((s) => s.category === selectedCat);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">Skill Taxonomy & Competencies</h2>
        <p className="text-xs text-slate-500">
          Standardized university skill catalog mapped across 12 domain categories
        </p>
      </div>

      {error && <Alert type="error" message={error} />}

      <div className="flex items-center gap-2 overflow-x-auto pb-2">
        <button
          onClick={() => setSelectedCat('All')}
          className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all shrink-0 ${
            selectedCat === 'All' ? 'bg-slate-800 text-white' : 'bg-white border border-slate-200 text-slate-700'
          }`}
        >
          All Categories ({skills.length})
        </button>
        {categories.map((c) => (
          <button
            key={c}
            onClick={() => setSelectedCat(c)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all shrink-0 ${
              selectedCat === c ? 'bg-brand-600 text-white' : 'bg-white border border-slate-200 text-slate-700'
            }`}
          >
            {c}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((skill) => (
          <div key={skill.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-2">
            <span className="rounded-full bg-brand-50 text-brand-700 border border-brand-200 px-2 py-0.5 text-[10px] font-bold">
              {skill.category}
            </span>
            <h4 className="text-sm font-bold text-slate-800">{skill.name}</h4>
            <p className="text-xs text-slate-500 leading-relaxed">{skill.description}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default SkillsManagement;
