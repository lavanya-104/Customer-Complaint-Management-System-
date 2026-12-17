import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { CheckCircle2, ArrowRight, Clock, FileText } from 'lucide-react';
import Button from '../components/Button';
import StatusBadge from '../components/StatusBadge';

export default function ComplaintSubmitted() {
  const location = useLocation();
  const complaint = location.state?.complaint;
  const ticketRef = complaint?.complaint_number || complaint?.complaintNumber || complaint?.id || 'CMP-Pending';
  const status = complaint?.status || 'Submitted';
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
      <div className="container" style={{ maxWidth: 540 }}>
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: '48px 36px',
            textAlign: 'center',
            borderRadius: 'var(--radius-lg)',
            boxShadow: 'var(--shadow-card)',
          }}
        >
          {/* Success Icon */}
          <div
            style={{
              width: 72,
              height: 72,
              borderRadius: '50%',
              backgroundColor: 'var(--status-resolved-bg)',
              color: 'var(--status-resolved-text)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 24px',
            }}
          >
            <CheckCircle2 size={38} strokeWidth={2.2} />
          </div>

          <span
            style={{
              textTransform: 'uppercase',
              fontSize: '0.78rem',
              fontWeight: 700,
              letterSpacing: '0.12em',
              color: 'var(--primary)',
            }}
          >
            Resolution Initiated
          </span>

          <h1 style={{ fontSize: '2rem', marginTop: 4, marginBottom: 12 }}>
            Complaint Submitted
          </h1>

          <p
            style={{
              fontSize: '0.95rem',
              color: 'var(--text-muted)',
              marginBottom: 28,
              lineHeight: 1.6,
            }}
          >
            Your complaint has been successfully logged with our customer service desk.
            Our team will review your submission and provide an update on this case.
          </p>

          {/* Ticket Metadata Placeholders (No fake IDs, per requirement) */}
          <div
            style={{
              backgroundColor: 'var(--bg-primary)',
              borderRadius: 'var(--radius-md)',
              border: '1px solid var(--surface-secondary-border)',
              padding: '20px',
              marginBottom: 32,
              textAlign: 'left',
              display: 'flex',
              flexDirection: 'column',
              gap: 12,
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.86rem', color: 'var(--text-muted)' }}>Ticket Reference:</span>
              <span
                style={{
                  fontSize: '0.86rem',
                  fontWeight: 600,
                  fontFamily: 'monospace',
                  color: 'var(--text-main)',
                }}
              >
                {ticketRef}
              </span>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.86rem', color: 'var(--text-muted)' }}>Current Status:</span>
              <StatusBadge status={status} />
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.86rem', color: 'var(--text-muted)' }}>Response Time:</span>
              <span style={{ fontSize: '0.86rem', color: 'var(--text-main)' }}>
                Within 24 to 48 hours
              </span>
            </div>
          </div>

          {/* Action buttons */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <Link to="/complaints" className="btn btn-primary btn-lg" style={{ width: '100%' }}>
              View My Complaints
              <ArrowRight size={18} />
            </Link>

            <Link to="/" className="btn btn-ghost btn-sm" style={{ alignSelf: 'center' }}>
              Return to Homepage
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
