import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  Sparkles,
  Lock,
  User,
  ArrowRight,
  Eye,
  EyeOff,
  AlertCircle
} from 'lucide-react';
import Button from '../components/common/Button';

export default function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();

  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const res = await login(identifier, password);
      if (res.success) {
        if (res.role === 'admin') {
          // Open Admin Dashboard (ResolveAI)
          navigate('/', { replace: true });
        } else {
          // Open User Dashboard (GoodSpace Storefront)
          window.location.href = res.targetUrl || (import.meta.env.PROD ? '/' : 'http://localhost:5173/');
        }
      } else {
        setError(res.error || 'Invalid credentials. Please verify your email and password.');
      }
    } catch (err) {
      setError('An error occurred during sign in. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#F8F6F8] via-[#EFEBF2] to-[#E3D9E8] flex flex-col justify-center items-center p-4 sm:p-6 font-sans">
      <div className="max-w-md w-full bg-white rounded-3xl shadow-dropdown border border-lavender/80 overflow-hidden">
        
        {/* Header */}
        <div className="p-6 sm:p-8 text-center border-b border-lavender/60 bg-gradient-to-b from-white to-bg-subtle/50">
          <div className="w-12 h-12 mx-auto rounded-2xl bg-gradient-to-tr from-forest to-forest-surface flex items-center justify-center text-white shadow-md mb-3">
            <Sparkles className="w-6 h-6 text-berry-200" />
          </div>
          <h1 className="text-2xl font-display font-bold text-forest tracking-tight">
            Ecosystem Login
          </h1>
          <p className="text-xs text-gray-500 mt-1 max-w-xs mx-auto">
            Sign in with your registered account credentials to access the platform.
          </p>
        </div>

        {/* Login Form */}
        <form onSubmit={handleSubmit} className="p-6 sm:p-8 space-y-4">
          {error && (
            <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center space-x-2">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {/* User ID / Email */}
          <div>
            <label className="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1.5">
              Email / Account ID
            </label>
            <div className="relative">
              <User className="w-4 h-4 text-gray-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                required
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="name@goodspace.eco"
                className="w-full pl-10 pr-4 py-2.5 text-xs sm:text-sm bg-bg-subtle/50 rounded-xl border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 text-forest placeholder-gray-400 transition-all"
              />
            </div>
          </div>

          {/* Password */}
          <div>
            <label className="block text-xs font-bold text-gray-700 uppercase tracking-wider mb-1.5">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 text-gray-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type={showPassword ? 'text' : 'password'}
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter password"
                className="w-full pl-10 pr-10 py-2.5 text-xs sm:text-sm bg-bg-subtle/50 rounded-xl border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 text-forest placeholder-gray-400 transition-all"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3.5 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 focus:outline-none"
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {/* Submit */}
          <div className="pt-2">
            <Button
              type="submit"
              variant="primary"
              size="lg"
              className="w-full justify-center shadow-md font-bold"
              disabled={loading}
            >
              {loading ? (
                <span>Signing in...</span>
              ) : (
                <span className="flex items-center space-x-2">
                  <span>Sign In</span>
                  <ArrowRight className="w-4 h-4" />
                </span>
              )}
            </Button>
          </div>
        </form>

      </div>
    </div>
  );
}
