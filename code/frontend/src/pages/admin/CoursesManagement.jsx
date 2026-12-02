import React, { useState, useEffect } from 'react';
import { capacityApi, adminApi, skillsApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import Modal from '../../components/Modal';
import { BookOpen, Plus, Clock, Search } from 'lucide-react';

const CoursesManagement = () => {
  const [courses, setCourses] = useState([]);
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const [formData, setFormData] = useState({
    title: '',
    provider: '',
    category: 'Artificial Intelligence',
    level: 'Intermediate',
    duration_hours: 20,
    description: '',
    url: '',
    skill_ids: [],
  });

  const loadCoursesAndSkills = async () => {
    try {
      setLoading(true);
      const [cRes, sRes] = await Promise.all([
        capacityApi.getCourses(),
        skillsApi.getAllSkills(),
      ]);
      setCourses(cRes.data);
      setSkills(sRes.data.skills || []);
    } catch (err) {
      setError('Failed to load course management data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCoursesAndSkills();
  }, []);

  const handleCreateCourse = async (e) => {
    e.preventDefault();
    try {
      await adminApi.createCourse(formData);
      setMessage('Course successfully added to university catalog!');
      setIsModalOpen(false);
      setFormData({
        title: '',
        provider: '',
        category: 'Artificial Intelligence',
        level: 'Intermediate',
        duration_hours: 20,
        description: '',
        url: '',
        skill_ids: [],
      });
      loadCoursesAndSkills();
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to create course.');
    }
  };

  const handleSkillToggle = (skillId) => {
    const current = [...formData.skill_ids];
    const index = current.indexOf(skillId);
    if (index > -1) {
      current.splice(index, 1);
    } else {
      current.push(skillId);
    }
    setFormData({ ...formData, skill_ids: current });
  };

  if (loading) return <LoadingSpinner text="Loading courses catalog..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Course Catalog Management</h2>
          <p className="text-xs text-slate-500">
            Add and manage verified upskilling modules and link competencies for AI recommendations
          </p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="flex items-center gap-2 rounded-xl bg-brand-600 px-4 py-2.5 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors"
        >
          <Plus className="h-4 w-4" />
          <span>Add New Course</span>
        </button>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-100 bg-slate-50 text-[11px] font-bold text-slate-500 uppercase">
              <tr>
                <th className="px-6 py-3">Course Title</th>
                <th className="px-4 py-3">Provider</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3">Level</th>
                <th className="px-4 py-3">Hours</th>
                <th className="px-6 py-3">Skills Targeted</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {courses.map((course) => (
                <tr key={course.id} className="hover:bg-slate-50 transition-colors">
                  <td className="px-6 py-3.5 font-bold text-slate-900">{course.title}</td>
                  <td className="px-4 py-3.5">{course.provider}</td>
                  <td className="px-4 py-3.5">
                    <span className="rounded bg-brand-50 text-brand-700 px-2 py-0.5 text-[10px] font-bold border border-brand-200">
                      {course.category}
                    </span>
                  </td>
                  <td className="px-4 py-3.5">{course.level}</td>
                  <td className="px-4 py-3.5">{course.duration_hours} hrs</td>
                  <td className="px-6 py-3.5">
                    <div className="flex flex-wrap gap-1">
                      {course.skills?.map((cs) => (
                        <span key={cs.id} className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] text-slate-600">
                          {cs.skill_name}
                        </span>
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal: Add New Course */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title="Add New Course to Catalog"
        maxWidth="max-w-lg"
      >
        <form onSubmit={handleCreateCourse} className="space-y-4 text-xs">
          <div>
            <label className="block font-bold text-slate-700 mb-1">Course Title</label>
            <input
              type="text"
              required
              placeholder="e.g., Deep Learning with PyTorch for Medical Imaging"
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Provider / Platform</label>
              <input
                type="text"
                required
                placeholder="e.g., NPTEL, Coursera, IEEE"
                value={formData.provider}
                onChange={(e) => setFormData({ ...formData, provider: e.target.value })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-slate-700 mb-1">Domain Category</label>
              <select
                value={formData.category}
                onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              >
                <option value="Machine Learning">Machine Learning</option>
                <option value="Artificial Intelligence">Artificial Intelligence</option>
                <option value="Data Science">Data Science</option>
                <option value="Cloud Computing">Cloud Computing</option>
                <option value="Cyber Security">Cyber Security</option>
                <option value="Teaching">Teaching</option>
                <option value="Research">Research</option>
                <option value="Academic Writing">Academic Writing</option>
                <option value="Leadership">Leadership</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Level</label>
              <select
                value={formData.level}
                onChange={(e) => setFormData({ ...formData, level: e.target.value })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              >
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Advanced">Advanced</option>
              </select>
            </div>

            <div>
              <label className="block font-bold text-slate-700 mb-1">Duration (Hours)</label>
              <input
                type="number"
                min="1"
                value={formData.duration_hours}
                onChange={(e) => setFormData({ ...formData, duration_hours: parseFloat(e.target.value) || 0 })}
                className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">Description</label>
            <textarea
              rows="3"
              placeholder="Syllabus outline and learning objectives..."
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">
              Select Covered Skills (For AI Match Engine)
            </label>
            <div className="max-h-36 overflow-y-auto border border-slate-200 rounded-xl p-2 space-y-1">
              {skills.map((sk) => (
                <label key={sk.id} className="flex items-center gap-2 text-xs p-1 hover:bg-slate-50 rounded cursor-pointer">
                  <input
                    type="checkbox"
                    checked={formData.skill_ids.includes(sk.id)}
                    onChange={() => handleSkillToggle(sk.id)}
                    className="accent-brand-600 rounded"
                  />
                  <span>{sk.name} <span className="text-slate-400 text-[10px]">({sk.category})</span></span>
                </label>
              ))}
            </div>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setIsModalOpen(false)}
              className="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-xl"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-xs font-bold text-white bg-brand-600 hover:bg-brand-700 rounded-xl shadow-md"
            >
              Create Course
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

export default CoursesManagement;
