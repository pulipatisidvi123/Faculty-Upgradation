import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { authApi } from '../../api';
import Alert from '../../components/Alert';
import { LogIn, GraduationCap, Shield, UserCheck } from 'lucide-react';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const res = await authApi.login({ email, password });
      login(res.data.user, res.data.faculty, res.data.access_token);

      if (res.data.user.role === 'SUPER_ADMIN' || res.data.user.role === 'ADMIN') {
        navigate('/admin/dashboard');
      } else {
        navigate('/faculty/dashboard');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Authentication failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const fillDemoCredentials = (demoEmail, demoPassword) => {
    setEmail(demoEmail);
    setPassword(demoPassword);
    setError('');
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-slate-100 via-brand-50/20 to-slate-200 p-4">
      <div className="w-full max-w-md space-y-6">
        {/* University Header */}
        <div className="text-center space-y-2">
          <div className="inline-flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-tr from-brand-700 to-brand-500 text-white font-black text-2xl shadow-lg shadow-brand-500/20">
            PRJ
          </div>
          <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Faculty Upgradation Platform
          </h2>
          <p className="text-xs text-slate-500 max-w-xs mx-auto">
            Capacity Building, Automated Performance Assessment and AI-Driven Analytics
          </p>
        </div>

        {/* Demo Quick Fill Buttons */}
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs space-y-2.5">
          <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block text-center">
            Quick Fill Demo Credentials
          </span>
          <div className="grid grid-cols-3 gap-2">
            <button
              type="button"
              onClick={() => fillDemoCredentials('faculty1@university.edu', 'Faculty@123')}
              className="flex flex-col items-center justify-center p-2.5 rounded-xl border border-slate-200 hover:border-brand-500 hover:bg-brand-50/40 text-slate-700 transition-all text-xs font-semibold group"
            >
              <GraduationCap className="h-4 w-4 text-brand-600 mb-1 group-hover:scale-110 transition-transform" />
              <span>Faculty</span>
            </button>
            <button
              type="button"
              onClick={() => fillDemoCredentials('admin1@university.edu', 'Admin@123')}
              className="flex flex-col items-center justify-center p-2.5 rounded-xl border border-slate-200 hover:border-amber-500 hover:bg-amber-50/40 text-slate-700 transition-all text-xs font-semibold group"
            >
              <UserCheck className="h-4 w-4 text-amber-600 mb-1 group-hover:scale-110 transition-transform" />
              <span>Admin</span>
            </button>
            <button
              type="button"
              onClick={() => fillDemoCredentials('superadmin@university.edu', 'Admin@123')}
              className="flex flex-col items-center justify-center p-2.5 rounded-xl border border-slate-200 hover:border-purple-500 hover:bg-purple-50/40 text-slate-700 transition-all text-xs font-semibold group"
            >
              <Shield className="h-4 w-4 text-purple-600 mb-1 group-hover:scale-110 transition-transform" />
              <span>Super Admin</span>
            </button>
          </div>
        </div>

        {/* Login Form Card */}
        <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-xl shadow-slate-200/50 space-y-5">
          {error && <Alert type="error" message={error} />}

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                University Email Address
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="faculty@university.edu"
                className="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-800 placeholder-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
                Password
              </label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-800 placeholder-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 rounded-xl bg-brand-600 py-3 text-sm font-bold text-white shadow-lg shadow-brand-600/30 hover:bg-brand-700 transition-all disabled:opacity-50"
            >
              <LogIn className="h-4 w-4" />
              <span>{loading ? 'Authenticating...' : 'Sign In'}</span>
            </button>
          </form>

          <div className="border-t border-slate-100 pt-4 text-center">
            <p className="text-xs text-slate-500">
              New faculty member?{' '}
              <Link to="/register" className="font-bold text-brand-600 hover:underline">
                Create an account
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;
