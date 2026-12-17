import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { User, Mail, Lock, AlertCircle } from 'lucide-react';
import Input from '../components/Input';
import Button from '../components/Button';
import { useAuth } from '../context/AuthContext';

export default function Register() {
  const navigate = useNavigate();
  const { register } = useAuth();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }
    setError('');
    setSubmitted(true);
    try {
      await register({
        fullName: fullName.trim(),
        email: email.trim(),
        password: password,
      });
      navigate('/orders');
    } catch (err) {
      setError(err.message || 'Registration failed. An account with this email may already exist.');
    } finally {
      setSubmitted(false);
    }
  };

  return (
    <div
      className="page-wrapper"
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '70vh',
      }}
    >
      <div className="container" style={{ maxWidth: 460 }}>
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: '40px 32px',
            borderRadius: 'var(--radius-lg)',
            boxShadow: 'var(--shadow-card)',
          }}
        >
          <div style={{ textAlign: 'center', marginBottom: 28 }}>
            <span
              style={{
                textTransform: 'uppercase',
                fontSize: '0.78rem',
                fontWeight: 700,
                letterSpacing: '0.1em',
                color: 'var(--primary)',
              }}
            >
              New Customer
            </span>
            <h1 style={{ fontSize: '1.85rem', marginTop: 4, marginBottom: 8 }}>
              Create an account
            </h1>
            <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>
              Join Goodspace to access your order histories and priority support.
            </p>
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
              label="Full Name"
              type="text"
              id="reg-name"
              placeholder="e.g. Eleanor Vance"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
              icon={<User size={16} />}
            />

            <Input
              label="Email Address"
              type="email"
              id="reg-email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              icon={<Mail size={16} />}
            />

            <Input
              label="Password"
              type="password"
              id="reg-password"
              placeholder="Create a strong password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              icon={<Lock size={16} />}
            />

            <Input
              label="Confirm Password"
              type="password"
              id="reg-confirm"
              placeholder="Re-enter your password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              error={error}
              required
              icon={<Lock size={16} />}
            />

            <Button
              type="submit"
              variant="primary"
              size="lg"
              style={{ width: '100%', marginTop: 8, marginBottom: 20 }}
              isLoading={submitted}
            >
              Create Account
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
            Already have an account?{' '}
            <Link to="/login" style={{ fontWeight: 600, color: 'var(--primary)' }}>
              Sign In
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
