import React from 'react';
import { NavLink, useLocation, useNavigate } from 'react-router-dom';
import { useApp } from '../../context/AppContext';
import { useAuth } from '../../context/AuthContext';
import {
  LayoutDashboard,
  AlertOctagon,
  Users,
  BarChart3,
  MessageSquareHeart,
  Settings,
  HelpCircle,
  X,
  Sparkles,
  ExternalLink,
  ShieldCheck,
  LogOut,
} from 'lucide-react';
import { APP_INFO } from '../../utils/constants';

const NAV_ITEMS = [
  { name: 'Overview', path: '/', icon: LayoutDashboard },
  { name: 'Complaints', path: '/complaints', icon: AlertOctagon, badgeKey: 'openComplaints' },
  { name: 'Customers', path: '/customers', icon: Users },
  { name: 'Analytics', path: '/analytics', icon: BarChart3 },
  { name: 'Voice of Customer', path: '/voc', icon: MessageSquareHeart },
  { name: 'Settings', path: '/settings', icon: Settings },
  { name: 'Help & Support', path: '/help', icon: HelpCircle },
];

export default function Sidebar() {
  const { sidebarOpen, closeSidebar } = useApp();
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  return (
    <>
      {/* Mobile Backdrop */}
      {sidebarOpen && (
        <div
          onClick={closeSidebar}
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden transition-opacity"
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 w-72 bg-forest text-gray-200 flex flex-col border-r border-forest-border transition-transform duration-300 ease-in-out lg:translate-x-0 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'
          }`}
      >
        {/* Brand Header */}
        <div className="p-5 flex items-center justify-between border-b border-forest-border/80">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-berry to-berry-accent flex items-center justify-center text-white shadow-berry-glow shrink-0">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-1.5">
                <span className="font-display font-bold text-lg text-white tracking-tight">
                  {APP_INFO.name}
                </span>
                <span className="text-[10px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded bg-berry-600/30 text-berry-200 border border-berry-500/30">
                  AI
                </span>
              </div>
              <p className="text-[11px] text-gray-400 font-medium">
                {APP_INFO.ecosystem}
              </p>
            </div>
          </div>

          {/* Mobile close button */}
          <button
            onClick={closeSidebar}
            className="lg:hidden p-1.5 rounded-lg text-gray-400 hover:text-white hover:bg-forest-surface"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Descriptor Tagline Banner */}
        <div className="mx-4 mt-4 p-3 rounded-xl bg-forest-surface/80 border border-forest-border text-[11px] text-gray-300 flex items-start space-x-2">
          <ShieldCheck className="w-4 h-4 text-berry shrink-0 mt-0.5" />
          <div>
            <div className="font-semibold text-white">{APP_INFO.descriptor}</div>
            <p className="text-gray-400 italic text-[10px] mt-0.5">"{APP_INFO.tagline}"</p>
          </div>
        </div>

        {/* Navigation Section */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          <div className="px-3 pb-2 text-[10px] font-bold uppercase tracking-wider text-gray-400">
            Core Modules
          </div>

          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;

            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={closeSidebar}
                className={({ isActive: active }) => `
                  group flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-medium transition-all duration-150
                  ${active
                    ? 'bg-berry text-white shadow-berry-glow font-semibold'
                    : 'text-gray-300 hover:bg-forest-surface hover:text-white'
                  }
                `}
              >
                <div className="flex items-center space-x-3">
                  <Icon
                    className={`w-4 h-4 transition-colors ${isActive ? 'text-white' : 'text-gray-400 group-hover:text-white'
                      }`}
                  />
                  <span>{item.name}</span>
                </div>
              </NavLink>
            );
          })}
        </nav>

        {/* Sidebar Footer / User Profile */}
        <div className="p-3.5 border-t border-forest-border bg-forest-950/60">
          <div className="flex items-center justify-between p-2 rounded-xl bg-forest-surface/70 border border-forest-border">
            <div className="flex items-center space-x-2.5 min-w-0">
              <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-mauve-dark to-berry flex items-center justify-center text-white text-xs font-bold uppercase shrink-0 shadow-sm">
                {user?.name ? user.name.split(' ').map(n => n[0]).join('') : 'AM'}
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-xs font-semibold text-white truncate">
                  {user?.name || 'Alex Morgan'}
                </p>
                <p className="text-[10px] text-gray-400 truncate">
                  {user?.role || 'Administrator'}
                </p>
              </div>
            </div>

            <button
              onClick={() => {
                logout();
                navigate('/login');
              }}
              title="Sign Out"
              className="p-1.5 rounded-lg text-gray-400 hover:text-rose-400 hover:bg-forest-border transition-colors"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>
    </>
  );
}
