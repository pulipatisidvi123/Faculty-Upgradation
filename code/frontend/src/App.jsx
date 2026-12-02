import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { NotificationProvider } from './context/NotificationContext';

import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';

// Auth Pages
import Login from './pages/auth/Login';
import Register from './pages/auth/Register';

// Faculty Pages
import FacultyDashboard from './pages/faculty/Dashboard';
import FacultyProfile from './pages/faculty/Profile';
import FacultyPerformance from './pages/faculty/Performance';
import FacultySkills from './pages/faculty/Skills';
import CapacityBuilding from './pages/faculty/CapacityBuilding';
import Courses from './pages/faculty/Courses';
import Recommendations from './pages/faculty/Recommendations';
import Goals from './pages/faculty/Goals';
import Achievements from './pages/faculty/Achievements';
import Notifications from './pages/faculty/Notifications';
import FacultyReports from './pages/faculty/Reports';

// Admin Pages
import AdminDashboard from './pages/admin/Dashboard';
import FacultyList from './pages/admin/FacultyList';
import FacultyDetail from './pages/admin/FacultyDetail';
import Departments from './pages/admin/Departments';
import CoursesManagement from './pages/admin/CoursesManagement';
import SkillsManagement from './pages/admin/SkillsManagement';
import RewardsManagement from './pages/admin/RewardsManagement';
import ReportsManagement from './pages/admin/ReportsManagement';
import AdminSettings from './pages/admin/Settings';

// Super Admin Pages
import UserManagement from './pages/superadmin/UserManagement';
import SystemSettings from './pages/superadmin/SystemSettings';

const RootRedirect = () => {
  const { user, isAuthenticated } = useAuth();
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  if (user?.role === 'SUPER_ADMIN' || user?.role === 'ADMIN') {
    return <Navigate to="/admin/dashboard" replace />;
  }
  return <Navigate to="/faculty/dashboard" replace />;
};

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <NotificationProvider>
          <Routes>
            {/* Public Routes */}
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />

            {/* Protected Routes Layout */}
            <Route element={<ProtectedRoute allowedRoles={['FACULTY', 'ADMIN', 'SUPER_ADMIN']} />}>
              <Route element={<Layout />}>
                {/* Faculty Portal */}
                <Route path="/faculty/dashboard" element={<FacultyDashboard />} />
                <Route path="/faculty/profile" element={<FacultyProfile />} />
                <Route path="/faculty/performance" element={<FacultyPerformance />} />
                <Route path="/faculty/skills" element={<FacultySkills />} />
                <Route path="/faculty/capacity-building" element={<CapacityBuilding />} />
                <Route path="/faculty/courses" element={<Courses />} />
                <Route path="/faculty/recommendations" element={<Recommendations />} />
                <Route path="/faculty/goals" element={<Goals />} />
                <Route path="/faculty/achievements" element={<Achievements />} />
                <Route path="/faculty/notifications" element={<Notifications />} />
                <Route path="/faculty/reports" element={<FacultyReports />} />

                {/* Admin Portal */}
                <Route element={<ProtectedRoute allowedRoles={['ADMIN', 'SUPER_ADMIN']} />}>
                  <Route path="/admin/dashboard" element={<AdminDashboard />} />
                  <Route path="/admin/faculty" element={<FacultyList />} />
                  <Route path="/admin/faculty/:id" element={<FacultyDetail />} />
                  <Route path="/admin/departments" element={<Departments />} />
                  <Route path="/admin/courses" element={<CoursesManagement />} />
                  <Route path="/admin/skills" element={<SkillsManagement />} />
                  <Route path="/admin/rewards" element={<RewardsManagement />} />
                  <Route path="/admin/reports" element={<ReportsManagement />} />
                  <Route path="/admin/settings" element={<AdminSettings />} />
                </Route>

                {/* Super Admin Portal */}
                <Route element={<ProtectedRoute allowedRoles={['SUPER_ADMIN']} />}>
                  <Route path="/superadmin/users" element={<UserManagement />} />
                  <Route path="/superadmin/settings" element={<SystemSettings />} />
                </Route>
              </Route>
            </Route>

            <Route path="/" element={<RootRedirect />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </NotificationProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
