import React, { createContext, useContext, useState, useEffect } from 'react';
import { apiClient } from '../services/api';

const AppContext = createContext(null);

const INITIAL_NOTIFICATIONS = [
  {
    id: 'notif-1',
    title: 'Urgent Payment Escalation',
    message: 'Marcus Vance reported duplicate charge on order checkout (CMP-2026-8802)',
    time: '12m ago',
    type: 'urgent',
    read: false,
    link: '/complaints?id=CMP-2026-8802'
  },
  {
    id: 'notif-2',
    title: 'Carrier Spike Anomaly',
    message: 'NLP cluster detected 38% increase in Chicago delivery delays',
    time: '45m ago',
    type: 'alert',
    read: false,
    link: '/voc'
  },
  {
    id: 'notif-3',
    title: 'Daily Resolution Target Met',
    message: 'Support team resolved 92% of target complaints today',
    time: '2h ago',
    type: 'success',
    read: true,
    link: '/analytics'
  }
];

export function AppProvider({ children }) {
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [backendConnected, setBackendConnected] = useState(true);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [globalSearch, setGlobalSearch] = useState('');
  const [notifications, setNotifications] = useState(INITIAL_NOTIFICATIONS);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  // Check backend health on mount
  useEffect(() => {
    async function checkBackend() {
      try {
        const res = await apiClient.get('/health', { timeout: 3000 });
        setBackendConnected(res.status === 200);
      } catch {
        setBackendConnected(false);
      }
    }
    checkBackend();
  }, []);

  const toggleSidebar = () => setSidebarOpen(prev => !prev);
  const closeSidebar = () => setSidebarOpen(false);

  const markAllNotificationsRead = () => {
    setNotifications(prev => prev.map(n => ({ ...n, read: true })));
  };

  const refreshData = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  const unreadCount = notifications.filter(n => !n.read).length;

  return (
    <AppContext.Provider
      value={{
        isDemoMode,
        setIsDemoMode,
        backendConnected,
        setBackendConnected,
        sidebarOpen,
        toggleSidebar,
        closeSidebar,
        globalSearch,
        setGlobalSearch,
        notifications,
        unreadCount,
        markAllNotificationsRead,
        refreshTrigger,
        refreshData,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
}
