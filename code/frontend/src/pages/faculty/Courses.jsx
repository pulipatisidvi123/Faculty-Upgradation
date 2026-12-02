import React, { useState, useEffect } from 'react';
import { capacityApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import { BookOpen, Search, Clock, Award, CheckCircle } from 'lucide-react';

const Courses = () => {
  const [courses, setCourses] = useState([]);
  const [myTrainings, setMyTrainings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const loadCourses = async () => {
    try {
      setLoading(true);
      const [courseRes, trainingRes] = await Promise.all([
        capacityApi.getCourses({ search, category: selectedCategory }),
        capacityApi.getMyTraining(),
      ]);
      setCourses(courseRes.data);
      setMyTrainings(trainingRes.data);
    } catch (err) {
      setError('Failed to load courses.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCourses();
  }, [selectedCategory]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    loadCourses();
  };

  const handleEnroll = async (courseId) => {
    try {
      await capacityApi.enrollCourse(courseId);
      setMessage('Enrolled successfully! Course is now added to your active training.');
      loadCourses();
      setTimeout(() => setMessage(''), 3500);
    } catch (err) {
      setError(err.response?.data?.error || 'Enrollment failed.');
    }
  };

  const enrolledCourseIds = new Set(
    myTrainings.map((t) => t.course_id).filter(Boolean)
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Faculty Course Repository</h2>
          <p className="text-xs text-slate-500">
            Browse verified courses and upskilling modules aligned with university curriculum and emerging domains
          </p>
        </div>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      {/* Search and Filters */}
      <div className="flex flex-col sm:flex-row items-center gap-3">
        <form onSubmit={handleSearchSubmit} className="relative flex-1 w-full">
          <Search className="absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search by title or provider (e.g. Scikit-Learn, NPTEL)..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-xl border border-slate-200 pl-10 pr-4 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
          />
        </form>

        <select
          value={selectedCategory}
          onChange={(e) => setSelectedCategory(e.target.value)}
          className="w-full sm:w-56 rounded-xl border border-slate-200 px-3 py-2 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
        >
          <option value="">All Categories</option>
          <option value="Machine Learning">Machine Learning</option>
          <option value="Artificial Intelligence">Artificial Intelligence</option>
          <option value="Data Science">Data Science</option>
          <option value="Cloud Computing">Cloud Computing</option>
          <option value="Cyber Security">Cyber Security</option>
          <option value="Teaching">Teaching & Pedagogy</option>
          <option value="Academic Writing">Academic Writing</option>
          <option value="Leadership">Leadership</option>
        </select>
      </div>

      {loading ? (
        <LoadingSpinner text="Searching course repository..." />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {courses.length === 0 ? (
            <div className="col-span-3 text-center py-12 text-slate-400 text-xs">
              No matching courses found.
            </div>
          ) : (
            courses.map((course) => {
              const isEnrolled = enrolledCourseIds.has(course.id);
              return (
                <div
                  key={course.id}
                  className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col justify-between hover:shadow-md transition-shadow"
                >
                  <div className="space-y-2.5">
                    <div className="flex items-center justify-between">
                      <span className="rounded-full bg-brand-50 text-brand-700 border border-brand-200 px-2 py-0.5 text-[10px] font-bold">
                        {course.category}
                      </span>
                      <span className="text-[10px] font-semibold text-slate-400">
                        {course.level}
                      </span>
                    </div>

                    <h4 className="text-sm font-bold text-slate-800 leading-snug">
                      {course.title}
                    </h4>

                    <p className="text-xs text-slate-500 line-clamp-2 leading-relaxed">
                      {course.description}
                    </p>

                    <div className="flex items-center gap-3 text-[11px] text-slate-400 pt-1">
                      <span className="font-semibold text-slate-700">{course.provider}</span>
                      <span>•</span>
                      <span className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {course.duration_hours} Hours
                      </span>
                    </div>

                    {course.skills && course.skills.length > 0 && (
                      <div className="flex flex-wrap gap-1 pt-1">
                        {course.skills.map((cs) => (
                          <span
                            key={cs.id}
                            className="rounded bg-slate-100 px-1.5 py-0.5 text-[9px] font-medium text-slate-600"
                          >
                            +{cs.target_gain} pts {cs.skill_name}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="border-t border-slate-100 mt-4 pt-3">
                    {isEnrolled ? (
                      <button
                        disabled
                        className="w-full flex items-center justify-center gap-1.5 rounded-xl bg-emerald-50 text-emerald-700 py-2 text-xs font-bold border border-emerald-200 cursor-default"
                      >
                        <CheckCircle className="h-3.5 w-3.5" />
                        Enrolled
                      </button>
                    ) : (
                      <button
                        onClick={() => handleEnroll(course.id)}
                        className="w-full rounded-xl bg-brand-600 py-2 text-xs font-bold text-white shadow-xs hover:bg-brand-700 transition-colors"
                      >
                        Enroll Now (+50 Pts on completion)
                      </button>
                    )}
                  </div>
                </div>
              );
            })
          )}
        </div>
      )}
    </div>
  );
};

export default Courses;
