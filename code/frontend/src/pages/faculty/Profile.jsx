import React, { useState, useEffect } from 'react';
import { facultyApi } from '../../api';
import { useAuth } from '../../context/AuthContext';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { User, Save, Building, Award, Calendar, BookOpen } from 'lucide-react';

const FacultyProfile = () => {
  const { updateFacultyProfile } = useAuth();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const [formData, setFormData] = useState({
    name: '',
    designation: '',
    qualification: '',
    experience: 0,
    research_interests: '',
    bio: '',
  });

  useEffect(() => {
    const loadProfile = async () => {
      try {
        setLoading(true);
        const res = await facultyApi.getProfile();
        setProfile(res.data);
        setFormData({
          name: res.data.name || '',
          designation: res.data.designation || '',
          qualification: res.data.qualification || '',
          experience: res.data.experience || 0,
          research_interests: res.data.research_interests || '',
          bio: res.data.bio || '',
        });
      } catch (err) {
        setError('Failed to load profile.');
      } finally {
        setLoading(false);
      }
    };
    loadProfile();
  }, []);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setSaving(true);

    try {
      const res = await facultyApi.updateProfile(formData);
      setProfile(res.data.faculty);
      updateFacultyProfile(res.data.faculty);
      setMessage('Profile updated successfully!');
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to update profile.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingSpinner text="Loading faculty profile..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-800">Faculty Profile</h2>
        <p className="text-xs text-slate-500">Manage your academic credentials, designation, and research profile</p>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Profile Overview Card */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs flex flex-col items-center text-center">
          <div className="flex h-24 w-24 items-center justify-center rounded-full bg-gradient-to-tr from-brand-600 to-brand-400 text-white font-extrabold text-3xl shadow-md mb-4">
            {formData.name.charAt(0) || 'F'}
          </div>
          <h3 className="text-base font-bold text-slate-800">{profile?.name}</h3>
          <p className="text-xs text-brand-600 font-semibold mt-0.5">{profile?.designation}</p>
          <p className="text-xs text-slate-400 mt-0.5">{profile?.email}</p>

          <div className="w-full border-t border-slate-100 my-5 pt-4 space-y-3 text-left text-xs">
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Faculty ID:</span>
              <span className="font-bold text-slate-800">{profile?.faculty_id}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Department:</span>
              <span className="font-bold text-slate-800">{profile?.department_name || 'CSE'}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Total Points:</span>
              <span className="font-bold text-amber-600">{profile?.total_points || 0} pts</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Badges Earned:</span>
              <span className="font-bold text-slate-800">{profile?.badges_count || 0}</span>
            </div>
          </div>
        </div>

        {/* Right Editable Form */}
        <div className="lg:col-span-2 rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Full Name
                </label>
                <input
                  type="text"
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  className="w-full rounded-xl border border-slate-200 px-3.5 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Designation
                </label>
                <input
                  type="text"
                  name="designation"
                  value={formData.designation}
                  onChange={handleChange}
                  className="w-full rounded-xl border border-slate-200 px-3.5 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Highest Qualification
                </label>
                <input
                  type="text"
                  name="qualification"
                  value={formData.qualification}
                  onChange={handleChange}
                  className="w-full rounded-xl border border-slate-200 px-3.5 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Experience (Years)
                </label>
                <input
                  type="number"
                  step="0.5"
                  min="0"
                  name="experience"
                  value={formData.experience}
                  onChange={handleChange}
                  className="w-full rounded-xl border border-slate-200 px-3.5 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                Research Interests (comma-separated)
              </label>
              <input
                type="text"
                name="research_interests"
                value={formData.research_interests}
                onChange={handleChange}
                placeholder="Deep Learning, Cloud Computing, Pedagogy, etc."
                className="w-full rounded-xl border border-slate-200 px-3.5 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                Academic Biography
              </label>
              <textarea
                rows="4"
                name="bio"
                value={formData.bio}
                onChange={handleChange}
                placeholder="Brief summary of professional journey and academic contributions..."
                className="w-full rounded-xl border border-slate-200 p-3 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
              />
            </div>

            <div className="flex justify-end pt-2">
              <button
                type="submit"
                disabled={saving}
                className="flex items-center gap-2 rounded-xl bg-brand-600 px-5 py-2.5 text-xs font-bold text-white shadow-md hover:bg-brand-700 transition-colors disabled:opacity-50"
              >
                <Save className="h-4 w-4" />
                <span>{saving ? 'Saving...' : 'Save Profile Changes'}</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default FacultyProfile;
