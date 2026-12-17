import React, { createContext, useContext, useState, useEffect } from 'react';
import { STATIC_USERS, validateStaticCredentials } from '../data/staticAuthData';

import { apiClient } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('resolveai_user') || localStorage.getItem('goodspace_auth_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [isAuthenticated, setIsAuthenticated] = useState(() => {
    return Boolean(user && user.role);
  });

  useEffect(() => {
    if (user) {
      localStorage.setItem('resolveai_user', JSON.stringify(user));
      localStorage.setItem('goodspace_auth_user', JSON.stringify(user));
      setIsAuthenticated(true);
    } else {
      localStorage.removeItem('resolveai_user');
      localStorage.removeItem('goodspace_auth_user');
      localStorage.removeItem('resolveai_token');
      setIsAuthenticated(false);
    }
  }, [user]);

  /**
   * Common login handler: tries live backend API first; falls back to static credentials
   */
  const login = async (identifier, password) => {
    try {
      const res = await apiClient.post('/auth/login', {
        email: identifier,
        password: password
      });
      if (res.data && res.data.access_token) {
        localStorage.setItem('resolveai_token', res.data.access_token);
        const userData = res.data.user || {};
        const liveUser = {
          id: userData.id || identifier,
          name: userData.full_name || 'Administrator',
          email: userData.email || identifier,
          role: userData.role || 'admin',
          department: userData.department || 'Customer Experience & Trust',
        };
        setUser(liveUser);
        setIsAuthenticated(true);
        const storefrontUrl = import.meta.env.PROD ? '/' : 'http://localhost:5173/';
        return {
          success: true,
          user: liveUser,
          role: liveUser.role,
          targetUrl: liveUser.role === 'admin' ? '/' : storefrontUrl,
          route: liveUser.role === 'admin' ? '/' : storefrontUrl,
        };
      }
    } catch {
      // If live login fails, attempt static fallback
    }

    const result = validateStaticCredentials(identifier, password);

    if (result.valid) {
      const fallbackToken = `admin-token-${Date.now()}`;
      localStorage.setItem('resolveai_token', fallbackToken);
      setUser(result.user);
      setIsAuthenticated(true);
      return {
        success: true,
        user: result.user,
        role: result.user.role,
        targetUrl: result.targetUrl,
        route: result.route,
      };
    }

    return {
      success: false,
      error: result.error || 'Invalid ID or Password.',
    };
  };

  const logout = () => {
    localStorage.removeItem('resolveai_user');
    localStorage.removeItem('goodspace_auth_user');
    localStorage.removeItem('resolveai_token');
    setUser(null);
    setIsAuthenticated(false);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated,
        login,
        logout,
        staticUsers: STATIC_USERS,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
