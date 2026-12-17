import React from 'react';
import { Link } from 'react-router-dom';
import { ShoppingBag, ArrowRight, Trash2, ArrowLeft } from 'lucide-react';
import EmptyState from '../components/EmptyState';
import QuantitySelector from '../components/QuantitySelector';
import { useCart } from '../context/CartContext';

export default function Cart() {
  const { cartItems, updateQuantity, removeFromCart, subtotal } = useCart();
  const total = subtotal;

  return (
    <div className="page-wrapper">
      <div className="container">
        {/* Header */}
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
            Shopping Bag
          </span>
          <h1 style={{ marginTop: 4 }}>Your Cart</h1>
        </div>

        {cartItems.length === 0 ? (
          /* Proper Empty State */
          <EmptyState
            icon={ShoppingBag}
            title="Your cart is empty."
            description="You haven't added any products to your bag yet. Explore our curated collections to find your essentials."
            actionLabel="Discover Products"
            actionLink="/products"
          />
        ) : (
          /* Cart List & Summary Layout */
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
              gap: 36,
              alignItems: 'start',
            }}
          >
            {/* Cart Item List */}
            <div className="card" style={{ padding: 0, overflow: 'hidden', backgroundColor: '#FFFFFF' }}>
              <div
                style={{
                  padding: '16px 24px',
                  borderBottom: '1px solid var(--surface-secondary-border)',
                  fontWeight: 600,
                  fontSize: '0.9rem',
                  display: 'flex',
                  justifyContent: 'space-between',
                }}
              >
                <span>Cart Items ({cartItems.length})</span>
                <Link to="/products" style={{ fontSize: '0.85rem', color: 'var(--primary)' }}>
                  + Continue Shopping
                </Link>
              </div>

              <div>
                {cartItems.map((item) => (
                  <div
                    key={item.id}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: 20,
                      gap: 16,
                      borderBottom: '1px solid var(--surface-secondary-soft)',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                      <div
                        style={{
                          width: 64,
                          height: 64,
                          borderRadius: 'var(--radius-sm)',
                          backgroundColor: 'var(--bg-muted)',
                          overflow: 'hidden',
                          flexShrink: 0,
                        }}
                      >
                        {item.image ? (
                          <img
                            src={item.image}
                            alt={item.name}
                            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                          />
                        ) : (
                          <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.7rem', color: 'var(--primary)' }}>
                            Goodspace
                          </div>
                        )}
                      </div>
                      <div>
                        <Link
                          to={`/products/${item.id}`}
                          style={{
                            fontSize: '0.96rem',
                            fontWeight: 600,
                            color: 'var(--text-main)',
                            display: 'block',
                            textDecoration: 'none',
                          }}
                        >
                          {item.name}
                        </Link>
                        <div style={{ color: 'var(--primary)', fontWeight: 600, marginTop: 4, fontSize: '0.9rem' }}>
                          ₹{Number(item.price).toLocaleString('en-IN')}
                        </div>
                      </div>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                      <QuantitySelector
                        value={item.quantity}
                        onChange={(qty) => updateQuantity(item.id, qty)}
                      />
                      <button
                        type="button"
                        onClick={() => removeFromCart(item.id)}
                        style={{
                          color: 'var(--text-light)',
                          background: 'none',
                          border: 'none',
                          cursor: 'pointer',
                          padding: 6,
                          display: 'flex',
                          alignItems: 'center',
                        }}
                        title="Remove item"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Order Summary */}
            <div
              className="card"
              style={{
                backgroundColor: '#FFFFFF',
                padding: 24,
                position: 'sticky',
                top: 96,
              }}
            >
              <h3 style={{ fontSize: '1.2rem', marginBottom: 20 }}>Order Summary</h3>

              <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 20 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.92rem' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Subtotal</span>
                  <span style={{ fontWeight: 600 }}>₹{subtotal.toLocaleString('en-IN')}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.92rem' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Standard Shipping</span>
                  <span style={{ color: 'var(--status-resolved-text)', fontWeight: 600 }}>Free</span>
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
                  <span>Total</span>
                  <span style={{ color: 'var(--primary)' }}>₹{total.toLocaleString('en-IN')}</span>
                </div>
              </div>

              <Link to="/checkout" className="btn btn-primary btn-lg" style={{ width: '100%' }}>
                Proceed to Checkout
                <ArrowRight size={18} />
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
