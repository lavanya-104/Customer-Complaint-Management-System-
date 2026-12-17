import React from 'react';
import { Link } from 'react-router-dom';
import { FileText, Calendar, ChevronRight, AlertCircle, Tag } from 'lucide-react';
import StatusBadge from './StatusBadge';

/**
 * Reusable ComplaintCard component
 * Displays customer's logged complaints from future API
 * @param {Object} complaint - { id, complaintNumber, orderId, productName, category, description, status, date }
 */
export default function ComplaintCard({
  complaint,
  className = '',
}) {
  if (!complaint) return null;

  const {
    id,
    complaintNumber = id ? `CMP-${id}` : 'CMP-XXXX',
    orderId,
    productName,
    category = 'General Issue',
    description = '',
    status = 'Submitted',
    date = 'Recent',
  } = complaint;

  return (
    <div
      className={`card complaint-card ${className}`}
      style={{
        backgroundColor: '#FFFFFF',
        padding: '20px 24px',
        marginBottom: 16,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: 12,
          paddingBottom: 14,
          borderBottom: '1px solid var(--surface-secondary-border)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div
            style={{
              width: 38,
              height: 38,
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--surface-secondary-soft)',
              color: 'var(--primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <FileText size={20} />
          </div>

          <div>
            <h4 style={{ fontSize: '1.05rem', fontWeight: 600, margin: 0, fontFamily: 'var(--font-sans)' }}>
              Complaint #{complaintNumber}
            </h4>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 4, color: 'var(--text-light)', fontSize: '0.8rem' }}>
              <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                <Calendar size={13} />
                {date}
              </span>
              {orderId && (
                <span>• Order #{orderId}</span>
              )}
            </div>
          </div>
        </div>

        <StatusBadge status={status} />
      </div>

      <div style={{ paddingTop: 14 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
          <span
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 4,
              fontSize: '0.78rem',
              fontWeight: 600,
              color: 'var(--primary)',
              backgroundColor: 'var(--primary-soft)',
              padding: '2px 8px',
              borderRadius: 'var(--radius-sm)',
            }}
          >
            <Tag size={12} />
            {category}
          </span>
          {productName && (
            <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              Product: <strong>{productName}</strong>
            </span>
          )}
        </div>

        {description && (
          <p
            style={{
              fontSize: '0.88rem',
              color: 'var(--text-muted)',
              marginBottom: 16,
              lineHeight: 1.5,
              display: '-webkit-box',
              WebkitLineClamp: 2,
              WebkitBoxOrient: 'vertical',
              overflow: 'hidden',
            }}
          >
            {description}
          </p>
        )}

        <div style={{ display: 'flex', justifyContent: 'flex-end', paddingTop: 6 }}>
          <Link
            to={`/complaints/${id}`}
            className="btn btn-secondary btn-sm"
          >
            View Ticket
            <ChevronRight size={14} />
          </Link>
        </div>
      </div>
    </div>
  );
}
