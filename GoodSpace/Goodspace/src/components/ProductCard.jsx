import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ShoppingBag, Star, Check } from 'lucide-react';
import Button from './Button';
import { useCart } from '../context/CartContext';

/**
 * Reusable ProductCard component
 * Displays product data with INR pricing, image fallback, and cart action.
 * @param {Object} product - { id, name, price, formattedPrice, category, image, rating, inStock }
 */
export default function ProductCard({
  product,
  onAddToCart,
  className = '',
}) {
  const { addToCart } = useCart();
  const [imgError, setImgError] = useState(false);
  const [justAdded, setJustAdded] = useState(false);

  useEffect(() => {
    setImgError(false);
  }, [product?.id, product?.image]);

  if (!product) return null;

  const {
    id,
    name = 'Product Title',
    price = 0,
    formattedPrice,
    category = 'Living Room',
    image,
    rating = 0,
    inStock = true,
  } = product;

  const displayPrice = formattedPrice || `₹${Number(price).toLocaleString('en-IN')}`;

  const handleAdd = (e) => {
    e.preventDefault();
    if (onAddToCart) {
      onAddToCart(product);
    } else {
      addToCart(product, 1);
    }
    setJustAdded(true);
    setTimeout(() => setJustAdded(false), 1600);
  };

  return (
    <div
      className={`card product-card ${className}`}
      style={{
        display: 'flex',
        flexDirection: 'column',
        padding: 0,
        overflow: 'hidden',
        height: '100%',
        transition: 'transform var(--transition-base), box-shadow var(--transition-base), border-color var(--transition-base)',
        backgroundColor: '#FFFFFF',
        borderRadius: 'var(--radius-md)',
      }}
    >
      <Link
        to={`/products/${id}`}
        style={{
          display: 'block',
          position: 'relative',
          paddingTop: '85%',
          backgroundColor: 'var(--bg-muted)',
          overflow: 'hidden',
        }}
      >
        {image && !imgError ? (
          <img
            src={image}
            alt={name}
            loading="lazy"
            onError={() => setImgError(true)}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transition: 'transform 0.4s ease',
            }}
          />
        ) : (
          <div
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: '100%',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--primary)',
              backgroundColor: 'var(--bg-subtle)',
              padding: 16,
              textAlign: 'center',
            }}
          >
            <span
              style={{
                fontFamily: 'var(--font-serif)',
                fontSize: '1.2rem',
                fontWeight: 600,
                letterSpacing: '0.02em',
              }}
            >
              Goodspace
            </span>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: 4 }}>
              {category}
            </span>
          </div>
        )}

        {category && (
          <span
            style={{
              position: 'absolute',
              top: 12,
              left: 12,
              backgroundColor: 'rgba(255, 255, 255, 0.94)',
              color: 'var(--text-main)',
              fontSize: '0.72rem',
              fontWeight: 600,
              padding: '3px 8px',
              borderRadius: 'var(--radius-sm)',
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              boxShadow: '0 2px 6px rgba(12, 23, 19, 0.08)',
            }}
          >
            {category}
          </span>
        )}
      </Link>

      <div
        style={{
          padding: '16px 18px 20px',
          display: 'flex',
          flexDirection: 'column',
          flex: 1,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
          {rating > 0 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 4, fontSize: '0.78rem', color: 'var(--primary)' }}>
              <Star size={13} fill="currentColor" />
              <span>{rating.toFixed(1)}</span>
            </div>
          )}
          <span style={{ fontSize: '0.78rem', color: inStock ? 'var(--status-resolved-text)' : 'var(--text-light)', marginLeft: 'auto' }}>
            {inStock ? 'In stock' : 'Out of stock'}
          </span>
        </div>

        <h4
          style={{
            fontSize: '0.98rem',
            fontFamily: 'var(--font-sans)',
            fontWeight: 600,
            marginBottom: 8,
            lineHeight: 1.35,
          }}
        >
          <Link
            to={`/products/${id}`}
            style={{ color: 'var(--text-main)', textDecoration: 'none' }}
          >
            {name}
          </Link>
        </h4>

        <div
          style={{
            marginTop: 'auto',
            paddingTop: 12,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderTop: '1px solid var(--surface-secondary-soft)',
          }}
        >
          <span
            style={{
              fontSize: '1.08rem',
              fontWeight: 700,
              color: 'var(--primary)',
              letterSpacing: '-0.01em',
            }}
          >
            {displayPrice}
          </span>

          <Button
            variant={justAdded ? 'secondary' : 'primary'}
            size="sm"
            onClick={handleAdd}
            disabled={!inStock}
            icon={justAdded ? <Check size={14} /> : <ShoppingBag size={14} />}
            style={{ minWidth: 72 }}
          >
            {justAdded ? 'Added' : 'Add'}
          </Button>
        </div>
      </div>
    </div>
  );
}
