import React from 'react';
import { Link } from 'react-router-dom';

export default function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer
      style={{
        backgroundColor: '#FFFFFF',
        borderTop: '1px solid var(--surface-secondary-border)',
        paddingTop: 48,
        paddingBottom: 40,
        marginTop: 'auto',
      }}
    >
      <div className="container">
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'space-between',
            alignItems: 'flex-start',
            gap: 36,
            paddingBottom: 36,
            borderBottom: '1px solid var(--surface-secondary-soft)',
          }}
        >
          {/* Brand info */}
          <div style={{ maxWidth: 340 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 12 }}>
              <span
                style={{
                  fontFamily: 'var(--font-serif)',
                  fontSize: '1.4rem',
                  fontWeight: 700,
                  letterSpacing: '0.01em',
                  color: 'var(--text-main)',
                }}
              >
                Goodspace
              </span>
              <span
                style={{
                  width: 5,
                  height: 5,
                  borderRadius: '50%',
                  backgroundColor: 'var(--primary)',
                }}
              />
            </div>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
              Mindfully designed home and lifestyle essentials. Thoughtfully crafted products with an
              integrated, customer-focused support ecosystem.
            </p>
          </div>

          {/* Links */}
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              gap: 48,
            }}
          >
            <div>
              <h5
                style={{
                  fontSize: '0.85rem',
                  fontFamily: 'var(--font-sans)',
                  fontWeight: 700,
                  textTransform: 'uppercase',
                  letterSpacing: '0.08em',
                  color: 'var(--text-main)',
                  marginBottom: 14,
                }}
              >
                Explore
              </h5>
              <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 10 }}>
                <li>
                  <Link to="/products" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    Products
                  </Link>
                </li>
                <li>
                  <Link to="/orders" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    My Orders
                  </Link>
                </li>
                <li>
                  <Link to="/complaints" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    Support & Complaints
                  </Link>
                </li>
              </ul>
            </div>

            <div>
              <h5
                style={{
                  fontSize: '0.85rem',
                  fontFamily: 'var(--font-sans)',
                  fontWeight: 700,
                  textTransform: 'uppercase',
                  letterSpacing: '0.08em',
                  color: 'var(--text-main)',
                  marginBottom: 14,
                }}
              >
                Company
              </h5>
              <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 10 }}>
                <li>
                  <a href="#about" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    About
                  </a>
                </li>
                <li>
                  <a href="#contact" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    Contact
                  </a>
                </li>
                <li>
                  <a href="#help" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    Help
                  </a>
                </li>
              </ul>
            </div>

            <div>
              <h5
                style={{
                  fontSize: '0.85rem',
                  fontFamily: 'var(--font-sans)',
                  fontWeight: 700,
                  textTransform: 'uppercase',
                  letterSpacing: '0.08em',
                  color: 'var(--text-main)',
                  marginBottom: 14,
                }}
              >
                Legal
              </h5>
              <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 10 }}>
                <li>
                  <a href="#privacy" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    Privacy
                  </a>
                </li>
                <li>
                  <a href="#terms" style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
                    Terms
                  </a>
                </li>
              </ul>
            </div>
          </div>
        </div>

        {/* Bottom copyright */}
        <div
          style={{
            paddingTop: 24,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: 12,
            fontSize: '0.82rem',
            color: 'var(--text-light)',
          }}
        >
          <span>© {currentYear} Goodspace Living Inc. All rights reserved.</span>
          <span>Customer Complaint Management Platform</span>
        </div>
      </div>
    </footer>
  );
}
