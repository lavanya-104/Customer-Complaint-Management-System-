import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Package, ShoppingBag, CheckCircle, ArrowRight } from 'lucide-react';
import OrderCard from '../components/OrderCard';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import { orderAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function Orders() {
  const location = useLocation();
  const { user, isAuthenticated } = useAuth();
  const [orders, setOrders] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  // Newly placed order notification state
  const justPlaced = location.state?.justPlaced;
  const newOrderId = location.state?.orderId;
  const newOrderNumber = location.state?.orderNumber;

  useEffect(() => {
    async function fetchOrders() {
      setIsLoading(true);
      setError('');
      try {
        const data = await orderAPI.getMyOrders();
        if (Array.isArray(data)) {
          setOrders(data);
        } else {
          setOrders([]);
        }
      } catch (err) {
        console.warn('Could not fetch orders:', err);
        // Only set error if no orders were recovered from local cache
        if (orders.length === 0) {
          if (!isAuthenticated) {
            setError('Please sign in to view your account order history.');
          } else {
            setError(err.message || 'Failed to retrieve orders. Showing locally saved orders if any.');
          }
        }
      } finally {
        setIsLoading(false);
      }
    }

    fetchOrders();
  }, [isAuthenticated]);

  return (
    <div className="page-wrapper">
      <div className="container" style={{ maxWidth: 840 }}>
        {/* Success Banner if Just Placed */}
        {justPlaced && (
          <div
            style={{
              padding: '18px 24px',
              marginBottom: 28,
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'rgba(34, 197, 94, 0.1)',
              border: '1.5px solid rgba(34, 197, 94, 0.35)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 16,
              flexWrap: 'wrap',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <CheckCircle size={24} color="#16A34A" style={{ flexShrink: 0 }} />
              <div>
                <h4 style={{ margin: 0, color: '#15803D', fontSize: '1.05rem', fontWeight: 700 }}>
                  Order Placed Successfully!
                </h4>
                <p style={{ margin: '4px 0 0', color: '#166534', fontSize: '0.88rem' }}>
                  Your order {newOrderNumber ? `(#${newOrderNumber})` : ''} has been confirmed and is being processed.
                </p>
              </div>
            </div>

            {newOrderId && (
              <Link
                to={`/orders/${newOrderId}`}
                className="btn btn-sm btn-primary"
                style={{ flexShrink: 0 }}
              >
                View Receipt
                <ArrowRight size={14} />
              </Link>
            )}
          </div>
        )}

        <div className="page-header">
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
          <h1 style={{ marginTop: 4 }}>My Orders</h1>
          <p className="subtitle">
            {isAuthenticated
              ? `Orders associated with ${user?.name || user?.fullName || 'your account'} (${user?.email || ''}).`
              : 'Track active shipments, view receipts, and manage order-related support.'}
          </p>
        </div>

        {error && orders.length === 0 && (
          <div
            style={{
              padding: '16px 20px',
              marginBottom: 24,
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'rgba(239, 68, 68, 0.08)',
              border: '1px solid rgba(239, 68, 68, 0.25)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 16,
            }}
          >
            <span style={{ color: '#DC2626', fontSize: '0.9rem' }}>{error}</span>
            <Link to="/login" className="btn btn-outline btn-sm" style={{ flexShrink: 0 }}>
              Sign In
            </Link>
          </div>
        )}

        {isLoading ? (
          <LoadingState count={3} />
        ) : orders && orders.length > 0 ? (
          <div>
            {orders.map((order) => (
              <OrderCard key={order.id} order={order} />
            ))}
          </div>
        ) : (
          <EmptyState
            icon={Package}
            title="No orders found."
            description="You have not placed any orders yet. Once you place an order, its real-time progress and history will be visible here."
            actionLabel="Start Shopping"
            actionLink="/products"
          />
        )}
      </div>
    </div>
  );
}
