import React, { useState, useRef, useEffect } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { ShoppingBag, User, Menu, X, ShieldAlert, LogOut, Package, LogIn, Sparkles } from 'lucide-react';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';

export default function Navbar({ cartCount: propCartCount }) {
  const { cartCount: contextCartCount } = useCart();
  const cartCount = propCartCount !== undefined ? propCartCount : contextCartCount;
  const { user, isAuthenticated, logout, quickLoginAs } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [profileMenuOpen, setProfileMenuOpen] = useState(false);
  const profileMenuRef = useRef(null);
  const navigate = useNavigate();

  // Close dropdown on outside click
  useEffect(() => {
    function handleClickOutside(event) {
      if (profileMenuRef.current && !profileMenuRef.current.contains(event.target)) {
        setProfileMenuOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleLogout = () => {
    logout();
    setProfileMenuOpen(false);
    navigate('/login');
  };

  const navLinks = [
    { name: 'Home', path: '/' },
    { name: 'Products', path: '/products' },
    { name: 'My Orders', path: '/orders' },
    { name: 'My Complaints', path: '/complaints' },
  ];

  return (
    <header
      style={{
        position: 'sticky',
        top: 0,
        zIndex: 100,
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(8px)',
        borderBottom: '1px solid var(--surface-secondary-border)',
      }}
    >
      <div
        className="container"
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          height: 72,
        }}
      >
        {/* Brand Logo */}
        <Link
          to="/"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 8,
            textDecoration: 'none',
          }}
        >
          <span
            style={{
              fontFamily: 'var(--font-serif)',
              fontSize: '1.65rem',
              fontWeight: 700,
              letterSpacing: '0.01em',
              color: 'var(--text-main)',
            }}
          >
            Goodspace
          </span>
          <span
            style={{
              width: 6,
              height: 6,
              borderRadius: '50%',
              backgroundColor: 'var(--primary)',
              marginTop: 6,
            }}
          />
        </Link>

        {/* Desktop Navigation Links */}
        <nav
          className="desktop-nav"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 32,
          }}
        >
          {navLinks.map((link) => (
            <NavLink
              key={link.path}
              to={link.path}
              end={link.path === '/'}
              style={({ isActive }) => ({
                fontSize: '0.92rem',
                fontWeight: isActive ? 600 : 500,
                color: isActive ? 'var(--primary)' : 'var(--text-main)',
                textDecoration: 'none',
                position: 'relative',
                padding: '8px 0',
                transition: 'color var(--transition-fast)',
              })}
            >
              {({ isActive }) => (
                <>
                  {link.name}
                  {isActive && (
                    <span
                      style={{
                        position: 'absolute',
                        bottom: 0,
                        left: 0,
                        right: 0,
                        height: 2,
                        backgroundColor: 'var(--primary)',
                        borderRadius: 2,
                      }}
                    />
                  )}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        {/* Right Actions: Cart & Profile & Mobile Toggle */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          {/* Quick Raise Complaint button */}
          <Link
            to="/complaints/new"
            className="btn btn-outline btn-sm desktop-only-btn"
            style={{ fontSize: '0.8rem', padding: '6px 12px' }}
          >
            <ShieldAlert size={14} />
            Raise Complaint
          </Link>

          {/* Cart Icon */}
          <Link
            to="/cart"
            style={{
              position: 'relative',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: 40,
              height: 40,
              borderRadius: '50%',
              color: 'var(--text-main)',
              transition: 'background-color var(--transition-fast)',
            }}
            aria-label="View shopping cart"
          >
            <ShoppingBag size={20} strokeWidth={1.8} />
            {cartCount > 0 && (
              <span
                style={{
                  position: 'absolute',
                  top: 4,
                  right: 4,
                  width: 17,
                  height: 17,
                  borderRadius: '50%',
                  backgroundColor: 'var(--primary)',
                  color: '#FFFFFF',
                  fontSize: '0.68rem',
                  fontWeight: 700,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                {cartCount}
              </span>
            )}
          </Link>

          {/* Unauthenticated Quick Sign In Button on Desktop */}
          {!isAuthenticated && (
            <Link
              to="/login"
              className="btn btn-primary btn-sm desktop-only-btn"
              style={{ fontSize: '0.82rem', padding: '6px 14px', gap: 6 }}
            >
              <LogIn size={14} />
              Sign In
            </Link>
          )}

          {/* Profile / Account Dropdown */}
          <div style={{ position: 'relative' }} ref={profileMenuRef}>
            <button
              type="button"
              onClick={() => setProfileMenuOpen(!profileMenuOpen)}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: 40,
                height: 40,
                borderRadius: '50%',
                backgroundColor: profileMenuOpen
                  ? 'var(--surface-secondary-soft)'
                  : isAuthenticated
                  ? 'rgba(160, 70, 104, 0.1)'
                  : 'transparent',
                color: isAuthenticated ? 'var(--primary)' : 'var(--text-main)',
                border: isAuthenticated ? '1.5px solid var(--primary-soft)' : '1px solid transparent',
                cursor: 'pointer',
                transition: 'background-color var(--transition-fast)',
              }}
              aria-label="Account profile and logout menu"
              title={isAuthenticated ? user?.name || 'Account' : 'Sign In'}
            >
              <User size={20} strokeWidth={1.8} />
            </button>

            {profileMenuOpen && (
              <div
                style={{
                  position: 'absolute',
                  right: 0,
                  marginTop: 8,
                  width: 250,
                  backgroundColor: '#FFFFFF',
                  borderRadius: 'var(--radius-md)',
                  boxShadow: 'var(--shadow-card)',
                  border: '1px solid var(--surface-secondary-border)',
                  zIndex: 110,
                  overflow: 'hidden',
                }}
              >
                {/* User Info Header or Sign In prompt */}
                {isAuthenticated ? (
                  <div
                    style={{
                      padding: '14px 16px',
                      borderBottom: '1px solid var(--surface-secondary-soft)',
                      backgroundColor: 'var(--bg-subtle)',
                    }}
                  >
                    <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-main)' }}>
                      {user?.name || user?.fullName || 'Customer'}
                    </div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: 2 }}>
                      {user?.email || 'customer@goodspace.eco'}
                    </div>
                    <span
                      style={{
                        display: 'inline-block',
                        marginTop: 6,
                        fontSize: '0.68rem',
                        fontWeight: 700,
                        textTransform: 'uppercase',
                        letterSpacing: '0.06em',
                        padding: '2px 8px',
                        borderRadius: 12,
                        backgroundColor: 'rgba(160, 70, 104, 0.1)',
                        color: 'var(--primary)',
                      }}
                    >
                      {user?.tier || 'Customer Account'}
                    </span>
                  </div>
                ) : (
                  <div
                    style={{
                      padding: '16px',
                      borderBottom: '1px solid var(--surface-secondary-soft)',
                      backgroundColor: 'var(--bg-subtle)',
                      textAlign: 'center',
                    }}
                  >
                    <div style={{ fontWeight: 700, fontSize: '0.92rem', color: 'var(--text-main)' }}>
                      Welcome to Goodspace
                    </div>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: '4px 0 12px' }}>
                      Sign in to view orders and track complaints.
                    </p>
                    <div style={{ display: 'flex', gap: 8, justifyContent: 'center' }}>
                      <Link
                        to="/login"
                        onClick={() => setProfileMenuOpen(false)}
                        className="btn btn-primary btn-sm"
                        style={{ fontSize: '0.8rem', flex: 1 }}
                      >
                        Sign In
                      </Link>
                      <button
                        type="button"
                        onClick={() => {
                          quickLoginAs(0);
                          setProfileMenuOpen(false);
                        }}
                        className="btn btn-outline btn-sm"
                        style={{ fontSize: '0.78rem', padding: '4px 8px' }}
                        title="Demo Sign In as Aarav Sharma"
                      >
                        <Sparkles size={12} color="var(--primary)" />
                        Demo
                      </button>
                    </div>
                  </div>
                )}

                {/* Navigation links */}
                <div style={{ padding: '6px 0' }}>
                  <Link
                    to="/orders"
                    onClick={() => setProfileMenuOpen(false)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 10,
                      padding: '8px 16px',
                      fontSize: '0.84rem',
                      color: 'var(--text-main)',
                      textDecoration: 'none',
                      transition: 'background-color var(--transition-fast)',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--surface-secondary-soft)')}
                    onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
                  >
                    <Package size={15} color="var(--text-muted)" />
                    <span>My Orders</span>
                  </Link>

                  <Link
                    to="/complaints"
                    onClick={() => setProfileMenuOpen(false)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 10,
                      padding: '8px 16px',
                      fontSize: '0.84rem',
                      color: 'var(--text-main)',
                      textDecoration: 'none',
                      transition: 'background-color var(--transition-fast)',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--surface-secondary-soft)')}
                    onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
                  >
                    <ShieldAlert size={15} color="var(--text-muted)" />
                    <span>My Complaints</span>
                  </Link>
                </div>

                {/* Logout / Switch Account Action if Authenticated */}
                {isAuthenticated && (
                  <div
                    style={{
                      padding: '6px 0',
                      borderTop: '1px solid var(--surface-secondary-soft)',
                    }}
                  >
                    <button
                      type="button"
                      onClick={handleLogout}
                      style={{
                        width: '100%',
                        display: 'flex',
                        alignItems: 'center',
                        gap: 10,
                        padding: '10px 16px',
                        fontSize: '0.84rem',
                        fontWeight: 600,
                        color: '#BE123C',
                        background: 'none',
                        border: 'none',
                        cursor: 'pointer',
                        textAlign: 'left',
                        transition: 'background-color var(--transition-fast)',
                      }}
                      onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#FFF1F2')}
                      onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
                    >
                      <LogOut size={15} color="#BE123C" />
                      <span>Sign Out</span>
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Mobile Hamburger Button */}
          <button
            type="button"
            className="mobile-toggle"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-label="Toggle navigation menu"
            style={{
              display: 'none',
              background: 'none',
              border: 'none',
              color: 'var(--text-main)',
              padding: 6,
              cursor: 'pointer',
            }}
          >
            {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer Menu */}
      {mobileMenuOpen && (
        <div
          className="mobile-nav"
          style={{
            backgroundColor: '#FFFFFF',
            borderTop: '1px solid var(--surface-secondary-border)',
            padding: '20px 24px',
            display: 'flex',
            flexDirection: 'column',
            gap: 16,
          }}
        >
          {navLinks.map((link) => (
            <NavLink
              key={link.path}
              to={link.path}
              end={link.path === '/'}
              onClick={() => setMobileMenuOpen(false)}
              style={({ isActive }) => ({
                fontSize: '1rem',
                fontWeight: isActive ? 600 : 500,
                color: isActive ? 'var(--primary)' : 'var(--text-main)',
                textDecoration: 'none',
                padding: '6px 0',
              })}
            >
              {link.name}
            </NavLink>
          ))}
          <div style={{ paddingTop: 12, borderTop: '1px solid var(--surface-secondary-border)', display: 'flex', flexDirection: 'column', gap: 10 }}>
            <Link
              to="/complaints/new"
              className="btn btn-outline btn-sm"
              onClick={() => setMobileMenuOpen(false)}
            >
              <ShieldAlert size={14} />
              Raise Complaint
            </Link>

            {isAuthenticated ? (
              <button
                type="button"
                onClick={handleLogout}
                className="btn btn-secondary btn-sm"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 8,
                  color: '#BE123C',
                  borderColor: '#FDA4AF',
                }}
              >
                <LogOut size={14} color="#BE123C" />
                <span>Sign Out ({user?.name || 'Customer'})</span>
              </button>
            ) : (
              <Link
                to="/login"
                className="btn btn-primary btn-sm"
                onClick={() => setMobileMenuOpen(false)}
              >
                <LogIn size={14} />
                <span>Sign In</span>
              </Link>
            )}
          </div>
        </div>
      )}

      <style>{`
        @media (max-width: 820px) {
          .desktop-nav {
            display: none !important;
          }
          .desktop-only-btn {
            display: none !important;
          }
          .mobile-toggle {
            display: flex !important;
          }
        }
      `}</style>
    </header>
  );
}
