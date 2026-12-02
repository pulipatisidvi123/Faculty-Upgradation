import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  User,
  Sliders,
  Award,
  BookOpen,
  Sparkles,
  Target,
  Trophy,
  FileText,
  Bell,
  Users,
  Building,
  Settings,
  ShieldAlert,
  GraduationCap
} from 'lucide-react';

const Sidebar = ({ isOpen, onClose }) => {
  const { user } = useAuth();
  const role = user?.role;

  const facultyLinks = [
    { to: '/faculty/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/faculty/profile', label: 'Profile', icon: User },
    { to: '/faculty/skills', label: 'Skills & Gaps', icon: Sliders },
    { to: '/faculty/performance', label: 'Performance Assessment', icon: Award },
    { to: '/faculty/capacity-building', label: 'Capacity Building', icon: GraduationCap },
    { to: '/faculty/courses', label: 'Course Catalog', icon: BookOpen },
    { to: '/faculty/recommendations', label: 'AI Recommendations', icon: Sparkles },
    { to: '/faculty/goals', label: 'Development Goals', icon: Target },
    { to: '/faculty/achievements', label: 'Badges & Rewards', icon: Trophy },
    { to: '/faculty/reports', label: 'Reports & Export', icon: FileText },
    { to: '/faculty/notifications', label: 'Notifications', icon: Bell },
  ];

  const adminLinks = [
    { to: '/admin/dashboard', label: 'Analytics Dashboard', icon: LayoutDashboard },
    { to: '/admin/faculty', label: 'Faculty Directory', icon: Users },
    { to: '/admin/departments', label: 'Department Analytics', icon: Building },
    { to: '/admin/courses', label: 'Manage Courses', icon: BookOpen },
    { to: '/admin/skills', label: 'Skill Taxonomy', icon: Sliders },
    { to: '/admin/rewards', label: 'Rewards & Badges', icon: Trophy },
    { to: '/admin/reports', label: 'University Reports', icon: FileText },
    { to: '/admin/settings', label: 'Performance Weights', icon: Settings },
  ];

  const superAdminLinks = [
    { to: '/superadmin/users', label: 'User Management', icon: ShieldAlert },
    { to: '/superadmin/settings', label: 'System Settings & Audit', icon: Settings },
  ];

  let links = facultyLinks;
  if (role === 'SUPER_ADMIN') {
    links = [...superAdminLinks, ...adminLinks];
  } else if (role === 'ADMIN') {
    links = adminLinks;
  }

  return (
    <>
      {/* Mobile backdrop */}
      {isOpen && (
        <div
          onClick={onClose}
          className="fixed inset-0 z-40 bg-slate-900/40 backdrop-blur-xs lg:hidden"
        />
      )}

      <aside
        className={`fixed top-16 bottom-0 left-0 z-40 w-64 border-r border-slate-200 bg-white transition-transform duration-200 ease-in-out lg:static lg:translate-x-0 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-full flex-col justify-between p-4 overflow-y-auto">
          <div className="space-y-1">
            <div className="px-3 py-2 text-[11px] font-bold uppercase tracking-wider text-slate-400">
              {role === 'FACULTY' ? 'Faculty Portal' : role === 'SUPER_ADMIN' ? 'Super Admin Portal' : 'Administration'}
            </div>
            {links.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={onClose}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-lg px-3 py-2.5 text-xs font-semibold transition-all ${
                      isActive
                        ? 'bg-brand-50 text-brand-700 border-l-4 border-brand-600 shadow-2xs font-bold'
                        : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                    }`
                  }
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </div>

          <div className="rounded-xl border border-slate-100 bg-gradient-to-br from-slate-50 to-brand-50/30 p-3 mt-4">
            <p className="text-[11px] font-semibold text-slate-700">Academic Year</p>
            <p className="text-xs font-bold text-brand-700">2025–2026 (Odd Sem)</p>
            <p className="text-[10px] text-slate-400 mt-1">PRJ_131 Integrated Tool</p>
          </div>
        </div>
      </aside>
    </>
  );
};

export default Sidebar;
