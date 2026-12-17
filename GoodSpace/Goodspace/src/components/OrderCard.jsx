import React from 'react';
import { Link } from 'react-router-dom';
import { Package, ChevronRight, Calendar, AlertCircle } from 'lucide-react';
import StatusBadge from './StatusBadge';
import Button from './Button';

/**
 * Reusable OrderCard component
 * Ready to display dynamic customer orders from backend
 * @param {Object} order - { id, orderNumber, date, status, itemsCount, totalAmount, formattedTotal, items }
 */
export default function OrderCard({
  order,
  className = '',
}) {
  if (!order) return null;

  const {
    id,
    orderNumber = order.order_number || (id ? `ORD-${id}` : 'ORD-XXXX'),
    date = order.date || (order.created_at ? new Date(order.created_at).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }) : 'Recent'),
    status = order.status || 'Confirmed',
    itemsCount = order.itemsCount || order.items_count || (order.items && order.items.length) || 1,
    totalAmount = order.totalAmount || order.total_amount || 0,
    formattedTotal = order.formattedTotal || order.formatted_total,
    items = [],
  } = order;

  const displayTotal = formattedTotal || `₹${Number(totalAmount).toLocaleString('en-IN')}`;

  return (
    <div
      className={`card order-card ${className}`}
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
          paddingBottom: 16,
          borderBottom: '1px solid var(--surface-secondary-border)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div
            style={{
              width: 38,
              height: 38,
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--bg-subtle)',
              color: 'var(--primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Package size={20} />
          </div>

          <div>
            <h4 style={{ fontSize: '1.05rem', fontWeight: 600, margin: 0, fontFamily: 'var(--font-sans)' }}>
              Order #{orderNumber}
            </h4>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginTop: 4, color: 'var(--text-light)', fontSize: '0.8rem' }}>
              <Calendar size={13} />
              <span>{date}</span>
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <StatusBadge status={status} />
        </div>
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: 16,
          paddingTop: 16,
        }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
            {itemsCount} {itemsCount === 1 ? 'item' : 'items'}
          </span>
          <span style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
            {displayTotal}
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <Link
            to={`/complaints/new?orderId=${id || ''}`}
            className="btn btn-ghost btn-sm"
            style={{ fontSize: '0.82rem', color: 'var(--accent)' }}
          >
            <AlertCircle size={14} />
            Need Help?
          </Link>

          <Link
            to={`/orders/${id}`}
            className="btn btn-secondary btn-sm"
          >
            View Details
            <ChevronRight size={14} />
          </Link>
        </div>
      </div>
    </div>
  );
}
