import React, { useState, useRef, useEffect } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import { useApp } from '../../context/AppContext';
import { useAuth } from '../../context/AuthContext';
import {
  Menu,
  Search,
  Bell,
  ChevronRight,
  Plus,
  User,
  Settings,
  HelpCircle,
  LogOut,
  ChevronDown
} from 'lucide-react';
import NotificationDropdown from './NotificationDropdown';
import Button from '../common/Button';

export default function Topbar({ onOpenNewComplaint }) {
  const { toggleSidebar, globalSearch, setGlobalSearch, unreadCount } = useApp();
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);

  const notifRef = useRef(null);
  const profileRef = useRef(null);

  // Close dropdowns on outside click
  useEffect(() => {
    function handleClickOutside(event) {
      if (notifRef.current && !notifRef.current.contains(event.target)) {
        setNotificationsOpen(false);
      }
      if (profileRef.current && !profileRef.current.contains(event.target)) {
        setProfileOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Compute breadcrumb title based on path
  const getPageMeta = (pathname) => {
    switch (pathname) {
      case '/':
        return { title: 'Overview Dashboard', section: 'Operations' };
      case '/complaints':
        return { title: 'Complaints Management', section: 'Triage & Resolution' };
      case '/customers':
        return { title: 'Customer Profiles', section: 'Directory' };
      case '/analytics':
        return { title: 'Resolution Analytics', section: 'Reports & Intelligence' };
      case '/voc':
        return { title: 'Voice of Customer (VoC)', section: 'NLP Synthesis' };
      case '/settings':
        return { title: 'Platform Settings', section: 'Administration' };
      case '/help':
        return { title: 'Help & Documentation', section: 'Support' };
      default:
        return { title: 'Dashboard', section: 'ResolveAI' };
    }
  };

  const { title, section } = getPageMeta(location.pathname);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    if (location.pathname !== '/complaints') {
      navigate(`/complaints?search=${encodeURIComponent(globalSearch)}`);
    }
  };

  return (
    <header className="sticky top-0 z-30 bg-white/95 backdrop-blur-md border-b border-lavender/80 shadow-subtle px-4 lg:px-8 py-3.5 flex items-center justify-between">
      {/* Left: Mobile Toggle & Breadcrumbs */}
      <div className="flex items-center space-x-3">
        <button
          onClick={toggleSidebar}
          className="lg:hidden p-2 rounded-xl text-forest hover:bg-bg-subtle focus:outline-none"
          aria-label="Toggle Navigation Menu"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div>
          <div className="hidden sm:flex items-center space-x-1.5 text-[11px] text-gray-400 font-medium">
            <Link to="/" className="hover:text-forest transition-colors">ResolveAI</Link>
            <ChevronRight className="w-3 h-3 text-gray-300" />
            <span className="text-gray-500">{section}</span>
          </div>
          <h1 className="text-base sm:text-lg font-bold text-forest tracking-tight leading-none mt-0.5">
            {title}
          </h1>
        </div>
      </div>

      {/* Right: Search, Quick Action, Notifications, User Menu */}
      <div className="flex items-center space-x-2 sm:space-x-3">
        {/* Global Search Input */}
        <form onSubmit={handleSearchSubmit} className="relative hidden md:block">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            placeholder="Search complaints, IDs, customers..."
            value={globalSearch}
            onChange={(e) => setGlobalSearch(e.target.value)}
            className="w-56 lg:w-72 pl-9 pr-4 py-1.5 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 transition-all text-gray-800 placeholder-gray-400"
          />
        </form>

        {/* Quick Log Complaint Button */}
        {onOpenNewComplaint && (
          <Button
            variant="primary"
            size="sm"
            icon={Plus}
            onClick={onOpenNewComplaint}
            className="shadow-sm hidden sm:inline-flex"
          >
            Log Complaint
          </Button>
        )}

        {/* Notification Bell Dropdown */}
        <div className="relative" ref={notifRef}>
          <button
            onClick={() => setNotificationsOpen(!notificationsOpen)}
            className="relative p-2 rounded-xl text-gray-600 hover:text-forest hover:bg-bg-subtle transition-colors focus:outline-none"
            aria-label="View notifications"
          >
            <Bell className="w-5 h-5" />
            {unreadCount > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2.5 h-2.5 bg-berry rounded-full ring-2 ring-white animate-pulse" />
            )}
          </button>

          {notificationsOpen && (
            <NotificationDropdown onClose={() => setNotificationsOpen(false)} />
          )}
        </div>

        {/* Admin Profile Dropdown */}
        <div className="relative" ref={profileRef}>
          <button
            onClick={() => setProfileOpen(!profileOpen)}
            className="flex items-center space-x-2 p-1.5 rounded-xl hover:bg-bg-subtle transition-colors focus:outline-none"
            aria-label="User account menu"
          >
            <div className="w-8 h-8 rounded-lg bg-forest text-white font-bold text-xs flex items-center justify-center shadow-sm">
              {user?.name ? user.name.split(' ').map(n => n[0]).join('') : 'AM'}
            </div>
            <div className="hidden lg:block text-left text-xs">
              <span className="font-semibold text-forest block leading-tight">{user?.name || 'Alex Morgan'}</span>
              <span className="text-[10px] text-gray-500 block">Lead Admin</span>
            </div>
            <ChevronDown className="w-3.5 h-3.5 text-gray-400 hidden lg:block" />
          </button>

          {profileOpen && (
            <div className="absolute right-0 mt-2 w-56 bg-white rounded-2xl shadow-dropdown border border-lavender z-50 py-1.5 animate-in fade-in zoom-in-95 duration-150">
              <div className="px-4 py-2 border-b border-lavender/60">
                <p className="text-xs font-semibold text-forest">{user?.name || 'Alex Morgan'}</p>
                <p className="text-[11px] text-gray-500 truncate">{user?.email || 'alex.morgan@goodspace.eco'}</p>
                <span className="inline-block mt-1 text-[9px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-berry-50 text-berry-700 border border-berry-200">
                  {user?.role || 'Admin'}
                </span>
              </div>

              <div className="py-1">
                <Link
                  to="/settings"
                  onClick={() => setProfileOpen(false)}
                  className="flex items-center space-x-2.5 px-4 py-2 text-xs text-gray-700 hover:bg-bg-subtle hover:text-forest transition-colors"
                >
                  <Settings className="w-4 h-4 text-gray-400" />
                  <span>Platform Settings</span>
                </Link>
                <Link
                  to="/help"
                  onClick={() => setProfileOpen(false)}
                  className="flex items-center space-x-2.5 px-4 py-2 text-xs text-gray-700 hover:bg-bg-subtle hover:text-forest transition-colors"
                >
                  <HelpCircle className="w-4 h-4 text-gray-400" />
                  <span>Help & API Docs</span>
                </Link>
              </div>

              <div className="pt-1 border-t border-lavender/60">
                <button
                  onClick={() => {
                    setProfileOpen(false);
                    logout();
                    navigate('/login');
                  }}
                  className="w-full flex items-center space-x-2.5 px-4 py-2 text-xs text-rose-700 hover:bg-rose-50 transition-colors text-left"
                >
                  <LogOut className="w-4 h-4 text-rose-600" />
                  <span>Sign Out</span>
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
