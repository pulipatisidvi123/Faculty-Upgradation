import React from 'react';
import { useNotifications } from '../../context/NotificationContext';
import { Bell, Check, CheckCheck, Clock } from 'lucide-react';

const Notifications = () => {
  const { notifications, unreadCount, markAsRead, markAllAsRead } = useNotifications();

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Notification Center</h2>
          <p className="text-xs text-slate-500">
            System announcements, badge alerts, course recommendations, and assessment updates
          </p>
        </div>
        {unreadCount > 0 && (
          <button
            onClick={markAllAsRead}
            className="flex items-center gap-1.5 rounded-xl bg-white border border-slate-200 px-3.5 py-2 text-xs font-bold text-brand-600 hover:bg-slate-50 shadow-xs"
          >
            <CheckCheck className="h-4 w-4" />
            <span>Mark All as Read ({unreadCount})</span>
          </button>
        )}
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden divide-y divide-slate-100">
        {notifications.length === 0 ? (
          <div className="p-12 text-center text-xs text-slate-400">
            You have no notifications.
          </div>
        ) : (
          notifications.map((notif) => (
            <div
              key={notif.id}
              className={`p-4 transition-colors flex items-start justify-between gap-4 ${
                notif.is_read ? 'bg-white' : 'bg-brand-50/30'
              }`}
            >
              <div className="flex items-start gap-3">
                <div
                  className={`mt-0.5 flex h-8 w-8 items-center justify-center rounded-xl shrink-0 ${
                    notif.type === 'success'
                      ? 'bg-emerald-100 text-emerald-700'
                      : notif.type === 'badge'
                      ? 'bg-amber-100 text-amber-700'
                      : notif.type === 'warning'
                      ? 'bg-rose-100 text-rose-700'
                      : 'bg-brand-100 text-brand-700'
                  }`}
                >
                  <Bell className="h-4 w-4" />
                </div>
                <div>
                  <h4 className="text-xs font-bold text-slate-800">{notif.title}</h4>
                  <p className="text-xs text-slate-600 mt-0.5 leading-relaxed">{notif.message}</p>
                  <p className="text-[10px] text-slate-400 mt-1 flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    {notif.created_at?.split('T')[0]}
                  </p>
                </div>
              </div>

              {!notif.is_read && (
                <button
                  onClick={() => markAsRead(notif.id)}
                  title="Mark as read"
                  className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-brand-600 transition-colors shrink-0"
                >
                  <Check className="h-4 w-4" />
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default Notifications;
