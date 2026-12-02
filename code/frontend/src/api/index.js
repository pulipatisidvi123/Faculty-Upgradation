import api from './axios';

export const authApi = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  getCurrentUser: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
};

export const facultyApi = {
  getProfile: () => api.get('/faculty/profile'),
  updateProfile: (data) => api.put('/faculty/profile', data),
  getDashboard: () => api.get('/faculty/dashboard'),
};

export const performanceApi = {
  getPerformance: () => api.get('/performance'),
  getHistory: () => api.get('/performance/history'),
  getSummary: () => api.get('/performance/summary'),
  submitAssessment: (data) => api.post('/performance', data),
  getQuizQuestions: () => api.get('/performance/quiz/questions'),
  saveQuizDraft: (data) => api.post('/performance/quiz/save-draft', data),
  submitQuiz: (data) => api.post('/performance/quiz/submit', data),
};

export const skillsApi = {
  getAllSkills: () => api.get('/skills'),
  getMySkills: () => api.get('/skills/my-skills'),
  addSkill: (data) => api.post('/skills/my-skills', data),
  updateSkillLevel: (id, data) => api.put(`/skills/my-skills/${id}`, data),
  getSkillGaps: () => api.get('/skills/gaps'),
};

export const capacityApi = {
  getCourses: (params) => api.get('/courses', { params }),
  getMyTraining: () => api.get('/training/my-training'),
  enrollCourse: (courseId) => api.post('/training/enroll', { course_id: courseId }),
  updateProgress: (data) => api.put('/training/progress', data),
  recordExternal: (data) => api.post('/training/record-external', data),
};

export const recommendationApi = {
  getRecommendations: () => api.get('/recommendations'),
  refreshRecommendations: () => api.post('/recommendations/refresh'),
  acceptRecommendation: (id) => api.post(`/recommendations/${id}/accept`),
  dismissRecommendation: (id) => api.post(`/recommendations/${id}/dismiss`),
};

export const goalsApi = {
  getGoals: () => api.get('/goals'),
  createGoal: (data) => api.post('/goals', data),
  updateGoal: (id, data) => api.put(`/goals/${id}`, data),
  logProgress: (id, data) => api.post(`/goals/${id}/progress`, data),
  deleteGoal: (id) => api.delete(`/goals/${id}`),
};

export const achievementsApi = {
  getBadges: () => api.get('/badges'),
  getRewards: () => api.get('/rewards'),
  getLeaderboard: () => api.get('/leaderboard'),
};

export const notificationsApi = {
  getNotifications: () => api.get('/notifications'),
  markRead: (id) => api.put(`/notifications/${id}/read`),
  markAllRead: () => api.put('/notifications/read-all'),
};

export const adminApi = {
  getFacultyDirectory: (params) => api.get('/admin/faculty', { params }),
  getFacultyDetail: (id) => api.get(`/admin/faculty/${id}`),
  assessFaculty: (facultyId) => api.post(`/admin/faculty/${facultyId}/assess`),
  getStatistics: () => api.get('/admin/statistics'),
  getDepartments: () => api.get('/admin/departments'),
  getWeights: () => api.get('/admin/settings/weights'),
  updateWeights: (data) => api.put('/admin/settings/weights', data),
  toggleLeaderboard: (enabled) => api.put('/admin/settings/leaderboard', { enabled }),
  createCourse: (data) => api.post('/admin/courses', data),
  getAuditLogs: () => api.get('/admin/audit-logs'),
};

export const superadminApi = {
  getUsers: () => api.get('/superadmin/users'),
  createAdmin: (data) => api.post('/superadmin/admins', data),
  toggleUserStatus: (id, isActive) => api.put(`/superadmin/users/${id}/status`, { is_active: isActive }),
  getSettings: () => api.get('/superadmin/settings'),
  updateSettings: (data) => api.put('/superadmin/settings', data),
};

export const reportsApi = {
  getFacultySummary: (facultyId) => api.get(`/reports/faculty/${facultyId}/summary`),
  getFacultyCsvUrl: (facultyId) => `/api/reports/faculty/${facultyId}/csv`,
  getAdminCsvUrl: () => `/api/reports/admin/overview-csv`,
};

export const mlApi = {
  predict: (data) => api.post('/ml/predict', data),
  getEvaluation: () => api.get('/ml/evaluation'),
  predictFaculty: (facultyId) => api.get(`/ml/faculty/${facultyId}`),
};

export const feedbackApi = {
  submitFeedback: (data) => api.post('/feedback', data),
  getFeedbackSummary: () => api.get('/feedback/summary'),
};
