import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Package, MapPin, AlertCircle, ShieldAlert, Check } from 'lucide-react';
import StatusBadge from '../components/StatusBadge';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import Button from '../components/Button';
import { orderAPI } from '../services/api';

export default function OrderDetails() {
  const { id } = useParams();
  const [order, setOrder] = useState(null); // Dynamic data, no hardcoded fake data
  const [isLoading, setIsLoading] = useState(true);

  const timelineSteps = [
    { key: 'ordered', label: 'Ordered' },
    { key: 'confirmed', label: 'Confirmed' },
    { key: 'shipped', label: 'Shipped' },
    { key: 'delivered', label: 'Delivered' },
  ];

  useEffect(() => {
    async function fetchOrderDetails() {
      setIsLoading(true);
      try {
        const data = await orderAPI.getOrderById(id);
        setOrder(data);
      } catch (err) {
        // Backend not yet available
        setOrder(null);
      } finally {
        setIsLoading(false);
      }
    }

    fetchOrderDetails();
  }, [id]);

  if (isLoading) {
    return (
      <div className="page-wrapper container">
        <LoadingState type="spinner" message="Retrieving order details..." />
      </div>
    );
  }

  // Graceful empty state when order ID is not found or backend not yet populated
  if (!order) {
    return (
      <div className="page-wrapper container" style={{ maxWidth: 760 }}>
        <div style={{ marginBottom: 24 }}>
          <Link to="/orders" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to Orders
          </Link>
        </div>

        <EmptyState
          icon={Package}
          title="Order not found"
          description={`Order #${id} is not present in the customer record system. Please verify the order number or contact support.`}
          actionLabel="View All Orders"
          actionLink="/orders"
        />

        {/* Still provide the prominent Raise Complaint shortcut */}
        <div
          className="card"
          style={{
            marginTop: 24,
            backgroundColor: '#FFFFFF',
            borderColor: 'var(--surface-secondary-border)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: 16,
            padding: 24,
          }}
        >
          <div>
            <h4 style={{ margin: 0, fontSize: '1rem', color: 'var(--text-main)' }}>
              Looking to report an issue for Order #{id}?
            </h4>
            <p style={{ margin: '4px 0 0', fontSize: '0.85rem' }}>
              You can log a formal complaint even before order synchronization finishes.
            </p>
          </div>
          <Link to={`/complaints/new?orderId=${id}`} className="btn btn-primary">
            <ShieldAlert size={16} />
            Raise a Complaint
          </Link>
        </div>
      </div>
    );
  }

  // When order is loaded from backend:
  const currentStepIndex = timelineSteps.findIndex(
    (step) => step.key === (order.statusKey || 'ordered').toLowerCase()
  );

  return (
    <div className="page-wrapper">
      <div className="container" style={{ maxWidth: 840 }}>
        {/* Back Link */}
        <div style={{ marginBottom: 24 }}>
          <Link to="/orders" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to My Orders
          </Link>
        </div>

        {/* Order Header */}
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: 28,
            marginBottom: 24,
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: 12,
              paddingBottom: 20,
              borderBottom: '1px solid var(--surface-secondary-border)',
            }}
          >
            <div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-light)', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
                Order Record
              </span>
              <h2 style={{ fontSize: '1.45rem', marginTop: 2 }}>
                Order #{order.orderNumber || order.id}
              </h2>
              <div style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: 4 }}>
                Placed on {order.date || 'Recent'}
              </div>
            </div>

            <StatusBadge status={order.status || 'Confirmed'} />
          </div>

          {/* Order Timeline */}
          <div style={{ padding: '24px 0 12px' }}>
            <div className="timeline">
              {timelineSteps.map((step, idx) => {
                const isCompleted = currentStepIndex >= idx;
                const isActive = currentStepIndex === idx;

                return (
                  <div
                    key={step.key}
                    className={`timeline-step ${isCompleted ? 'completed' : ''} ${isActive ? 'active' : ''}`}
                  >
                    <div className="timeline-node">
                      {isCompleted ? <Check size={14} strokeWidth={3} /> : idx + 1}
                    </div>
                    <span className="timeline-label">{step.label}</span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Product Information */}
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: 24,
            marginBottom: 24,
          }}
        >
          <h3 style={{ fontSize: '1.15rem', marginBottom: 16 }}>Items in this Order</h3>

          {order.items && order.items.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              {order.items.map((item, idx) => (
                <div
                  key={idx}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: 16,
                    paddingBottom: 16,
                    borderBottom: '1px solid var(--surface-secondary-soft)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                    <div
                      style={{
                        width: 56,
                        height: 56,
                        borderRadius: 'var(--radius-sm)',
                        backgroundColor: 'var(--bg-muted)',
                        overflow: 'hidden',
                      }}
                    >
                      {item.image && (
                        <img
                          src={item.image}
                          alt={item.name}
                          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                        />
                      )}
                    </div>
                    <div>
                      <h4 style={{ fontSize: '0.96rem', margin: 0 }}>{item.name}</h4>
                      <div style={{ fontSize: '0.82rem', color: 'var(--text-light)', marginTop: 2 }}>
                        Qty: {item.quantity} × ₹{Number(item.price || item.unitPrice || item.unit_price || 0).toLocaleString('en-IN')}
                      </div>
                    </div>
                  </div>

                  <div style={{ fontWeight: 600, color: 'var(--text-main)' }}>
                    ₹{Number((item.price || item.unitPrice || item.unit_price || 0) * (item.quantity || 1)).toLocaleString('en-IN')}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p style={{ color: 'var(--text-light)', fontSize: '0.9rem' }}>
              No item details loaded from backend yet.
            </p>
          )}

          {/* Pricing Totals */}
          <div
            style={{
              paddingTop: 16,
              display: 'flex',
              flexDirection: 'column',
              gap: 8,
              maxWidth: 320,
              marginLeft: 'auto',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
              <span style={{ color: 'var(--text-muted)' }}>Total Amount</span>
              <span style={{ fontWeight: 700, color: 'var(--primary)', fontSize: '1.05rem' }}>
                ₹{Number(order.totalAmount || order.total_amount || 0).toLocaleString('en-IN')}
              </span>
            </div>
          </div>
        </div>

        {/* Delivery Address */}
        {order.deliveryAddress && (
          <div
            className="card"
            style={{
              backgroundColor: '#FFFFFF',
              padding: 24,
              marginBottom: 24,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
              <MapPin size={18} color="var(--primary)" />
              <h3 style={{ fontSize: '1.15rem', margin: 0 }}>Delivery Address</h3>
            </div>
            <p style={{ margin: 0, fontSize: '0.92rem', lineHeight: 1.6, color: 'var(--text-muted)' }}>
              {typeof order.deliveryAddress === 'string' ? (
                order.deliveryAddress
              ) : (
                <>
                  {order.deliveryAddress.fullName && <strong>{order.deliveryAddress.fullName}<br /></strong>}
                  {order.deliveryAddress.address && <>{order.deliveryAddress.address}<br /></>}
                  {order.deliveryAddress.city && <>{order.deliveryAddress.city}, {order.deliveryAddress.state} - {order.deliveryAddress.pincode}</>}
                </>
              )}
            </p>
          </div>
        )}

        {/* Crucial Section: Prominent "Raise a Complaint" connection */}
        <div
          className="card"
          style={{
            backgroundColor: 'var(--bg-subtle)',
            borderColor: 'var(--surface-secondary)',
            padding: 28,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: 20,
          }}
        >
          <div style={{ maxWidth: 480 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--primary)', marginBottom: 6 }}>
              <AlertCircle size={20} />
              <h3 style={{ fontSize: '1.15rem', margin: 0 }}>Having an issue with this order?</h3>
            </div>
            <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--text-main)' }}>
              Report damaged items, missing packages, delivery delays, or payment discrepancies.
              Our automated intake system logs your ticket immediately.
            </p>
          </div>

          <Link
            to={`/complaints/new?orderId=${order.id || id}`}
            className="btn btn-primary btn-lg"
          >
            <ShieldAlert size={18} />
            Raise a Complaint
          </Link>
        </div>
      </div>
    </div>
  );
}
