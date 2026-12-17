import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { CreditCard, QrCode, Banknote, ShieldCheck, ArrowLeft, CheckCircle, AlertCircle, UserCheck } from 'lucide-react';
import Input from '../components/Input';
import Button from '../components/Button';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { orderAPI } from '../services/api';

export default function Checkout() {
  const navigate = useNavigate();
  const { cartItems, subtotal, clearCart } = useCart();
  const { user, ensureCustomerSession, isAuthenticated } = useAuth();

  // Delivery Form State - initialized from authenticated user if available
  const [formData, setFormData] = useState({
    fullName: user?.name || user?.fullName || '',
    phone: user?.phone || '',
    address: user?.address || '',
    city: user?.city || '',
    state: user?.state || '',
    pincode: user?.pincode || '',
  });

  const [paymentMethod, setPaymentMethod] = useState('card');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [orderError, setOrderError] = useState('');

  // Keep form data populated if user changes or signs in
  useEffect(() => {
    if (user) {
      setFormData((prev) => ({
        fullName: prev.fullName || user.name || user.fullName || '',
        phone: prev.phone || user.phone || '',
        address: prev.address || user.address || '',
        city: prev.city || user.city || '',
        state: prev.state || user.state || '',
        pincode: prev.pincode || user.pincode || '',
      }));
    }
  }, [user]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handlePlaceOrder = async (e) => {
    e.preventDefault();
    if (cartItems.length === 0) {
      alert('Your cart is empty. Please add items before proceeding to checkout.');
      navigate('/products');
      return;
    }

    setIsSubmitting(true);
    setOrderError('');

    try {
      // Ensure customer session exists so order is immediately bound and user is never told to sign in
      const activeUser = ensureCustomerSession({
        fullName: formData.fullName,
        phone: formData.phone,
        email: user?.email,
      });

      const orderPayload = {
        customerId: activeUser?.id,
        items: cartItems.map((item) => ({
          productId: String(item.id),
          product_id: String(item.id),
          id: String(item.id),
          name: item.name,
          productName: item.name,
          price: Number(item.price),
          unitPrice: Number(item.price),
          quantity: Number(item.quantity),
          image: item.image,
        })),
        deliveryAddress: {
          fullName: formData.fullName,
          phone: formData.phone,
          address: formData.address,
          city: formData.city,
          state: formData.state,
          pincode: formData.pincode,
          email: activeUser?.email,
        },
        paymentMethod: paymentMethod.toUpperCase(),
      };

      const placedOrder = await orderAPI.createOrder(orderPayload);
      clearCart();

      // Navigate to orders and immediately reflect the new order
      navigate('/orders', {
        state: {
          justPlaced: true,
          orderId: placedOrder.id,
          orderNumber: placedOrder.orderNumber || placedOrder.order_number,
        },
      });
    } catch (err) {
      console.error('Failed to place order:', err);
      setOrderError(err.message || 'Unable to complete order placement. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="page-wrapper">
      <div className="container">
        {/* Navigation Breadcrumb */}
        <div style={{ marginBottom: 24 }}>
          <Link to="/cart" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to Cart
          </Link>
        </div>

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
            Final Step
          </span>
          <h1 style={{ marginTop: 4 }}>Checkout</h1>
          <p className="subtitle">
            Provide delivery coordinates and select your preferred payment route.
          </p>
        </div>

        {orderError && (
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              padding: '14px 18px',
              marginBottom: 24,
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'rgba(239, 68, 68, 0.08)',
              border: '1px solid rgba(239, 68, 68, 0.25)',
              color: '#DC2626',
              fontSize: '0.9rem',
            }}
          >
            <AlertCircle size={18} style={{ flexShrink: 0 }} />
            <span>{orderError}</span>
          </div>
        )}

        {/* Customer Account Indicator */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: 12,
            padding: '12px 18px',
            marginBottom: 24,
            borderRadius: 'var(--radius-md)',
            backgroundColor: isAuthenticated ? 'rgba(34, 197, 94, 0.08)' : 'var(--bg-subtle)',
            border: `1px solid ${isAuthenticated ? 'rgba(34, 197, 94, 0.25)' : 'var(--surface-secondary-border)'}`,
            fontSize: '0.88rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            {isAuthenticated ? (
              <UserCheck size={18} color="#16A34A" />
            ) : (
              <ShieldCheck size={18} color="var(--primary)" />
            )}
            <span>
              {isAuthenticated ? (
                <>
                  Signed in as <strong>{user?.name || user?.fullName}</strong> ({user?.email})
                </>
              ) : (
                'Instant guest checkout enabled. Your order will be placed and tracked without requiring a password.'
              )}
            </span>
          </div>

          {!isAuthenticated && (
            <Link
              to="/login"
              style={{
                fontSize: '0.84rem',
                fontWeight: 600,
                color: 'var(--primary)',
                textDecoration: 'none',
              }}
            >
              Sign in to use saved address →
            </Link>
          )}
        </div>

        <form onSubmit={handlePlaceOrder}>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
              gap: 36,
              alignItems: 'start',
            }}
          >
            {/* Left: Delivery Info & Payment */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: 28 }}>
              {/* Delivery Information Card */}
              <div className="card" style={{ backgroundColor: '#FFFFFF', padding: 28 }}>
                <h3 style={{ fontSize: '1.25rem', marginBottom: 20 }}>
                  Delivery Information
                </h3>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                  <Input
                    label="Full Name"
                    name="fullName"
                    value={formData.fullName}
                    onChange={handleInputChange}
                    placeholder="e.g. Maya Lin"
                    required
                  />

                  <Input
                    label="Phone Number"
                    name="phone"
                    type="tel"
                    value={formData.phone}
                    onChange={handleInputChange}
                    placeholder="+91 98765 43210"
                    required
                  />
                </div>

                <Input
                  label="Street Address"
                  name="address"
                  value={formData.address}
                  onChange={handleInputChange}
                  placeholder="Apartment, suite, or street address"
                  required
                />

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 16 }}>
                  <Input
                    label="City"
                    name="city"
                    value={formData.city}
                    onChange={handleInputChange}
                    placeholder="City"
                    required
                  />

                  <Input
                    label="State / Province"
                    name="state"
                    value={formData.state}
                    onChange={handleInputChange}
                    placeholder="State"
                    required
                  />

                  <Input
                    label="Pincode / ZIP"
                    name="pincode"
                    value={formData.pincode}
                    onChange={handleInputChange}
                    placeholder="560001"
                    required
                  />
                </div>
              </div>

              {/* Payment Method Card */}
              <div className="card" style={{ backgroundColor: '#FFFFFF', padding: 28 }}>
                <h3 style={{ fontSize: '1.25rem', marginBottom: 20 }}>
                  Payment Method
                </h3>

                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                  {/* Card Option */}
                  <label
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '16px 20px',
                      border: `1.5px solid ${paymentMethod === 'card' ? 'var(--primary)' : 'var(--surface-secondary-border)'}`,
                      borderRadius: 'var(--radius-sm)',
                      backgroundColor: paymentMethod === 'card' ? 'var(--primary-soft)' : '#FFFFFF',
                      cursor: 'pointer',
                      transition: 'border-color var(--transition-fast)',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                      <input
                        type="radio"
                        name="paymentMethod"
                        value="card"
                        checked={paymentMethod === 'card'}
                        onChange={(e) => setPaymentMethod(e.target.value)}
                        style={{ accentColor: 'var(--primary)' }}
                      />
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.92rem' }}>Credit / Debit Card</div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-light)' }}>
                          Visa, Mastercard, RuPay, American Express
                        </div>
                      </div>
                    </div>
                    <CreditCard size={20} color="var(--primary)" />
                  </label>

                  {/* UPI Option */}
                  <label
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '16px 20px',
                      border: `1.5px solid ${paymentMethod === 'upi' ? 'var(--primary)' : 'var(--surface-secondary-border)'}`,
                      borderRadius: 'var(--radius-sm)',
                      backgroundColor: paymentMethod === 'upi' ? 'var(--primary-soft)' : '#FFFFFF',
                      cursor: 'pointer',
                      transition: 'border-color var(--transition-fast)',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                      <input
                        type="radio"
                        name="paymentMethod"
                        value="upi"
                        checked={paymentMethod === 'upi'}
                        onChange={(e) => setPaymentMethod(e.target.value)}
                        style={{ accentColor: 'var(--primary)' }}
                      />
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.92rem' }}>Instant UPI</div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-light)' }}>
                          Google Pay, PhonePe, Paytm, or BHIM UPI
                        </div>
                      </div>
                    </div>
                    <QrCode size={20} color="var(--primary)" />
                  </label>

                  {/* Cash on Delivery Option */}
                  <label
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '16px 20px',
                      border: `1.5px solid ${paymentMethod === 'cod' ? 'var(--primary)' : 'var(--surface-secondary-border)'}`,
                      borderRadius: 'var(--radius-sm)',
                      backgroundColor: paymentMethod === 'cod' ? 'var(--primary-soft)' : '#FFFFFF',
                      cursor: 'pointer',
                      transition: 'border-color var(--transition-fast)',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                      <input
                        type="radio"
                        name="paymentMethod"
                        value="cod"
                        checked={paymentMethod === 'cod'}
                        onChange={(e) => setPaymentMethod(e.target.value)}
                        style={{ accentColor: 'var(--primary)' }}
                      />
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.92rem' }}>Cash on Delivery</div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-light)' }}>
                          Pay with cash or UPI upon delivery
                        </div>
                      </div>
                    </div>
                    <Banknote size={20} color="var(--primary)" />
                  </label>
                </div>
              </div>
            </div>

            {/* Right: Order Summary */}
            <div
              className="card"
              style={{
                backgroundColor: '#FFFFFF',
                padding: 24,
                position: 'sticky',
                top: 96,
              }}
            >
              <h3 style={{ fontSize: '1.2rem', marginBottom: 16 }}>Order Summary</h3>

              {cartItems.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 16 }}>
                  {cartItems.map((item) => (
                    <div key={item.id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.88rem' }}>
                      <span style={{ color: 'var(--text-main)', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {item.quantity} × {item.name}
                      </span>
                      <span style={{ fontWeight: 600 }}>
                        ₹{(item.price * item.quantity).toLocaleString('en-IN')}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <div
                  style={{
                    padding: '16px',
                    backgroundColor: 'var(--bg-primary)',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px dashed var(--surface-secondary-border)',
                    marginBottom: 20,
                    fontSize: '0.86rem',
                    color: 'var(--text-muted)',
                    textAlign: 'center',
                  }}
                >
                  Order items and price breakdown will be populated from your active cart session upon backend connection.
                </div>
              )}

              <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 20, borderTop: '1px solid var(--surface-secondary-soft)', paddingTop: 14 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.92rem' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Items Subtotal</span>
                  <span style={{ fontWeight: 600 }}>
                    {subtotal > 0 ? `₹${subtotal.toLocaleString('en-IN')}` : '--'}
                  </span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.92rem' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Delivery Fee</span>
                  <span style={{ color: 'var(--status-resolved-text)', fontWeight: 600 }}>Complimentary</span>
                </div>
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    paddingTop: 14,
                    borderTop: '1px solid var(--surface-secondary-border)',
                    fontSize: '1.15rem',
                    fontWeight: 700,
                  }}
                >
                  <span>Grand Total</span>
                  <span style={{ color: 'var(--primary)' }}>
                    {subtotal > 0 ? `₹${subtotal.toLocaleString('en-IN')}` : '--'}
                  </span>
                </div>
              </div>

              <Button
                type="submit"
                variant="primary"
                size="lg"
                style={{ width: '100%', marginBottom: 16 }}
                isLoading={isSubmitting}
              >
                Place Order
              </Button>

              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 8,
                  justifyContent: 'center',
                  fontSize: '0.8rem',
                  color: 'var(--text-light)',
                }}
              >
                <ShieldCheck size={14} color="var(--primary)" />
                Encrypted & protected checkout
              </div>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
