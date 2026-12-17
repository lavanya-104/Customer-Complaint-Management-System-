import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../../context/AppContext';
import { Bell, CheckCheck, AlertCircle, Info, CheckCircle2 } from 'lucide-react';

export default function NotificationDropdown({ onClose }) {
  const { notifications, unreadCount, markAllNotificationsRead } = useApp();
  const navigate = useNavigate();

  const handleNotificationClick = (notif) => {
    if (notif.link) {
      navigate(notif.link);
    }
    onClose();
  };

  return (
    <div className="absolute right-0 mt-2 w-80 sm:w-96 bg-white rounded-2xl shadow-dropdown border border-lavender z-50 overflow-hidden animate-in fade-in zoom-in-95 duration-150">
      <div className="p-3.5 bg-bg-subtle border-b border-lavender flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Bell className="w-4 h-4 text-forest" />
          <span className="font-semibold text-xs text-forest">Notifications</span>
          {unreadCount > 0 && (
            <span className="px-1.5 py-0.5 rounded-full text-[10px] font-bold bg-berry text-white">
              {unreadCount} new
            </span>
          )}
        </div>

        {unreadCount > 0 && (
          <button
            onClick={markAllNotificationsRead}
            className="text-[11px] text-berry font-medium hover:underline flex items-center space-x-1"
          >
            <CheckCheck className="w-3.5 h-3.5" />
            <span>Mark all read</span>
          </button>
        )}
      </div>

      <div className="max-h-80 overflow-y-auto divide-y divide-lavender/40">
        {notifications.length === 0 ? (
          <div className="p-6 text-center text-xs text-gray-500">
            No notifications at this time.
          </div>
        ) : (
          notifications.map((notif) => {
            const isUnread = !notif.read;
            return (
              <div
                key={notif.id}
                onClick={() => handleNotificationClick(notif)}
                className={`p-3.5 hover:bg-bg-subtle transition-colors cursor-pointer flex items-start space-x-3 ${
                  isUnread ? 'bg-berry-50/40' : ''
                }`}
              >
                <div className="mt-0.5 shrink-0">
                  {notif.type === 'urgent' ? (
                    <AlertCircle className="w-4 h-4 text-rose-600" />
                  ) : notif.type === 'alert' ? (
                    <Info className="w-4 h-4 text-amber-600" />
                  ) : (
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  )}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <p className={`text-xs font-medium truncate ${isUnread ? 'text-forest font-semibold' : 'text-gray-700'}`}>
                      {notif.title}
                    </p>
                    <span className="text-[10px] text-gray-400 shrink-0 ml-2">
                      {notif.time}
                    </span>
                  </div>
                  <p className="text-[11px] text-gray-600 mt-0.5 line-clamp-2 leading-relaxed">
                    {notif.message}
                  </p>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
