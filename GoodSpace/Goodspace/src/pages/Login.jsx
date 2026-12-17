import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { Mail, Lock, ArrowRight, ShieldCheck, AlertCircle, Sparkles, Check } from 'lucide-react';
import Input from '../components/Input';
import Button from '../components/Button';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, quickLoginAs, demoCustomers } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState('');

  const redirectTarget = location.state?.from || '/orders';

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitted(true);
    try {
      await login(email, password);
      navigate(redirectTarget);
    } catch (err) {
      setError(err.message || 'Authentication failed. Please verify your credentials.');
    } finally {
      setSubmitted(false);
    }
  };

  const handleDemoSignIn = async (index) => {
    setError('');
    try {
      const demoUser = quickLoginAs(index);
      navigate(redirectTarget);
    } catch (err) {
      setError('Could not sign in with demo customer.');
    }
  };

  return (
    <div
      className="page-wrapper"
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '75vh',
        padding: '32px 16px',
      }}
    >
      <div className="container" style={{ maxWidth: 460 }}>
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: '36px 32px',
            borderRadius: 'var(--radius-lg)',
            boxShadow: 'var(--shadow-card)',
          }}
        >
          <div style={{ textAlign: 'center', marginBottom: 24 }}>
            <span
              style={{
                textTransform: 'uppercase',
                fontSize: '0.78rem',
                fontWeight: 700,
                letterSpacing: '0.1em',
                color: 'var(--primary)',
              }}
            >
              Customer Account
            </span>
            <h1 style={{ fontSize: '1.85rem', marginTop: 4, marginBottom: 8 }}>
              Welcome back
            </h1>
            <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>
              Sign in to manage your orders, track shipments, and raise complaints.
            </p>
          </div>

          {/* Quick Demo Sign In Box */}
          <div
            style={{
              padding: '14px 16px',
              marginBottom: 24,
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'var(--bg-subtle)',
              border: '1px solid var(--surface-secondary-border)',
            }}
          >
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: 10,
                fontSize: '0.8rem',
                fontWeight: 600,
                color: 'var(--text-main)',
              }}
            >
              <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <Sparkles size={14} color="var(--primary)" />
                Quick 1-Click Demo Login:
              </span>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
              <button
                type="button"
                onClick={() => handleDemoSignIn(0)}
                className="btn btn-outline btn-sm"
                style={{
                  fontSize: '0.78rem',
                  padding: '6px 8px',
                  whiteSpace: 'nowrap',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  textAlign: 'center',
                }}
              >
                Aarav Sharma
              </button>
              <button
                type="button"
                onClick={() => handleDemoSignIn(1)}
                className="btn btn-outline btn-sm"
                style={{
                  fontSize: '0.78rem',
                  padding: '6px 8px',
                  whiteSpace: 'nowrap',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  textAlign: 'center',
                }}
              >
                Priya Shah
              </button>
            </div>
          </div>

          {error && (
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                padding: '12px 16px',
                marginBottom: 20,
                borderRadius: 'var(--radius-md)',
                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                border: '1px solid rgba(239, 68, 68, 0.3)',
                color: '#DC2626',
                fontSize: '0.88rem',
              }}
            >
              <AlertCircle size={18} style={{ flexShrink: 0 }} />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <Input
              label="Email Address"
              type="email"
              id="login-email"
              placeholder="aarav.sharma@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              icon={<Mail size={16} />}
            />

            <Input
              label="Password"
              type="password"
              id="login-password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              icon={<Lock size={16} />}
            />

            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: 24,
                fontSize: '0.85rem',
              }}
            >
              <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', color: 'var(--text-muted)' }}>
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  style={{ accentColor: 'var(--primary)', cursor: 'pointer' }}
                />
                Remember me
              </label>

              <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                Demo pass: <code style={{ color: 'var(--primary)' }}>CustomerPass123!</code>
              </span>
            </div>

            <Button
              type="submit"
              variant="primary"
              size="lg"
              style={{ width: '100%', marginBottom: 20 }}
              isLoading={submitted}
            >
              Sign In
            </Button>
          </form>

          <div
            style={{
              textAlign: 'center',
              paddingTop: 16,
              borderTop: '1px solid var(--surface-secondary-soft)',
              fontSize: '0.88rem',
              color: 'var(--text-muted)',
            }}
          >
            Don't have an account?{' '}
            <Link to="/register" style={{ fontWeight: 600, color: 'var(--primary)' }}>
              Create an account
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
