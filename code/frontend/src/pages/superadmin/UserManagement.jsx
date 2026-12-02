import React, { useState, useEffect } from 'react';
import { superadminApi } from '../../api';
import LoadingSpinner from '../../components/LoadingSpinner';
import Alert from '../../components/Alert';
import Modal from '../../components/Modal';
import { Users, UserPlus, ShieldAlert, CheckCircle, XCircle } from 'lucide-react';

const UserManagement = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const [newAdminData, setNewAdminData] = useState({
    name: '',
    email: '',
    password: '',
  });

  const loadUsers = async () => {
    try {
      setLoading(true);
      const res = await superadminApi.getUsers();
      setUsers(res.data);
    } catch (err) {
      setError('Failed to load user accounts.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, []);

  const handleCreateAdmin = async (e) => {
    e.preventDefault();
    try {
      await superadminApi.createAdmin(newAdminData);
      setMessage('Administrator account created successfully!');
      setIsModalOpen(false);
      setNewAdminData({ name: '', email: '', password: '' });
      loadUsers();
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to create administrator.');
    }
  };

  const handleToggleStatus = async (id, currentStatus) => {
    try {
      await superadminApi.toggleUserStatus(id, !currentStatus);
      setUsers((prev) =>
        prev.map((u) => (u.id === id ? { ...u, is_active: !currentStatus } : u))
      );
      setMessage(`User status updated to ${!currentStatus ? 'Active' : 'Deactivated'}.`);
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setError('Failed to update user status.');
    }
  };

  if (loading) return <LoadingSpinner text="Fetching user accounts..." />;

  const getRoleBadge = (role) => {
    switch (role) {
      case 'SUPER_ADMIN':
        return <span className="rounded-full bg-purple-100 text-purple-800 border border-purple-200 px-2 py-0.5 text-[10px] font-bold">Super Admin</span>;
      case 'ADMIN':
        return <span className="rounded-full bg-amber-100 text-amber-800 border border-amber-200 px-2 py-0.5 text-[10px] font-bold">Admin</span>;
      default:
        return <span className="rounded-full bg-blue-100 text-blue-800 border border-blue-200 px-2 py-0.5 text-[10px] font-bold">Faculty</span>;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">User Account Management</h2>
          <p className="text-xs text-slate-500">
            Super Administrator controls: Manage user access, create administrators, and enable/disable accounts
          </p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="flex items-center gap-2 rounded-xl bg-purple-600 px-4 py-2.5 text-xs font-bold text-white shadow-md hover:bg-purple-700 transition-colors"
        >
          <UserPlus className="h-4 w-4" />
          <span>Create Administrator</span>
        </button>
      </div>

      {message && <Alert type="success" message={message} />}
      {error && <Alert type="error" message={error} />}

      <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-100 bg-slate-50 text-[11px] font-bold text-slate-500 uppercase">
              <tr>
                <th className="px-6 py-3">User Name</th>
                <th className="px-4 py-3">Email Address</th>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Account Status</th>
                <th className="px-4 py-3">Created Date</th>
                <th className="px-6 py-3 text-right">Access Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-slate-50 transition-colors">
                  <td className="px-6 py-3.5 font-bold text-slate-900">{u.name}</td>
                  <td className="px-4 py-3.5 font-mono text-slate-600">{u.email}</td>
                  <td className="px-4 py-3.5">{getRoleBadge(u.role)}</td>
                  <td className="px-4 py-3.5">
                    {u.is_active ? (
                      <span className="flex items-center gap-1 font-bold text-emerald-600 text-[11px]">
                        <CheckCircle className="h-3.5 w-3.5" />
                        Active
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 font-bold text-rose-600 text-[11px]">
                        <XCircle className="h-3.5 w-3.5" />
                        Disabled
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-3.5 text-slate-400">{u.created_at?.split('T')[0]}</td>
                  <td className="px-6 py-3.5 text-right">
                    {u.role !== 'SUPER_ADMIN' && (
                      <button
                        onClick={() => handleToggleStatus(u.id, u.is_active)}
                        className={`rounded-lg px-2.5 py-1 text-[11px] font-bold transition-colors ${
                          u.is_active
                            ? 'bg-rose-50 text-rose-700 hover:bg-rose-100'
                            : 'bg-emerald-50 text-emerald-700 hover:bg-emerald-100'
                        }`}
                      >
                        {u.is_active ? 'Disable' : 'Enable'}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal: Create Admin */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title="Create New University Administrator"
      >
        <form onSubmit={handleCreateAdmin} className="space-y-4 text-xs">
          <div>
            <label className="block font-bold text-slate-700 mb-1">Full Name</label>
            <input
              type="text"
              required
              placeholder="e.g. Prof. Rajesh Verma"
              value={newAdminData.name}
              onChange={(e) => setNewAdminData({ ...newAdminData, name: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">University Email</label>
            <input
              type="email"
              required
              placeholder="admin@university.edu"
              value={newAdminData.email}
              onChange={(e) => setNewAdminData({ ...newAdminData, email: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block font-bold text-slate-700 mb-1">Temporary Password</label>
            <input
              type="password"
              required
              placeholder="••••••••"
              value={newAdminData.password}
              onChange={(e) => setNewAdminData({ ...newAdminData, password: e.target.value })}
              className="w-full rounded-xl border border-slate-200 p-2.5 text-xs text-slate-800 focus:border-brand-500 focus:outline-none"
            />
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
              className="px-4 py-2 text-xs font-bold text-white bg-purple-600 hover:bg-purple-700 rounded-xl shadow-md"
            >
              Create Administrator
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

export default UserManagement;
