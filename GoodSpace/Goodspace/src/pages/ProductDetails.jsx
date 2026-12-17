import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Star, ShoppingBag, ShieldCheck, Truck, RefreshCw, PackageX, Check } from 'lucide-react';
import Button from '../components/Button';
import QuantitySelector from '../components/QuantitySelector';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import { productAPI } from '../services/api';
import { useCart } from '../context/CartContext';

export default function ProductDetails() {
  const { id } = useParams();
  const { addToCart } = useCart();
  const [product, setProduct] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [quantity, setQuantity] = useState(1);
  const [addedNotice, setAddedNotice] = useState(false);
  const [imgError, setImgError] = useState(false);

  useEffect(() => {
    setImgError(false);
    async function fetchProduct() {
      setIsLoading(true);
      try {
        const data = await productAPI.getProductById(id);
        setProduct(data);
      } catch (err) {
        console.warn('Product not found:', err);
        setProduct(null);
      } finally {
        setIsLoading(false);
      }
    }

    fetchProduct();
  }, [id]);

  const handleAddToCart = () => {
    if (!product) return;
    addToCart(product, quantity);
    setAddedNotice(true);
    setTimeout(() => setAddedNotice(false), 2500);
  };

  if (isLoading) {
    return (
      <div className="page-wrapper container">
        <LoadingState type="spinner" message="Loading product details..." />
      </div>
    );
  }

  // State when product ID is invalid or not found
  if (!product) {
    return (
      <div className="page-wrapper container">
        <div style={{ marginBottom: 24 }}>
          <Link to="/products" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to Products
          </Link>
        </div>

        <EmptyState
          icon={PackageX}
          title="Product not available"
          description={`Product with identifier #${id} could not be found in our catalogue.`}
          actionLabel="Return to Catalog"
          actionLink="/products"
        />
      </div>
    );
  }

  const displayPrice = product.formattedPrice || `₹${Number(product.price || 0).toLocaleString('en-IN')}`;

  return (
    <div className="page-wrapper">
      <div className="container">
        {/* Breadcrumb back link */}
        <div style={{ marginBottom: 28 }}>
          <Link to="/products" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to Products
          </Link>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
            gap: 48,
            alignItems: 'start',
          }}
        >
          {/* Product Image Area */}
          <div
            className="card"
            style={{
              padding: 0,
              overflow: 'hidden',
              backgroundColor: 'var(--bg-muted)',
              aspectRatio: '1/1',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              position: 'relative',
              borderRadius: 'var(--radius-lg)',
            }}
          >
            {product.image && !imgError ? (
              <img
                src={product.image}
                alt={product.name}
                onError={() => setImgError(true)}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
            ) : (
              <div
                style={{
                  textAlign: 'center',
                  color: 'var(--primary)',
                  letterSpacing: '0.08em',
                  fontFamily: 'var(--font-serif)',
                  fontSize: '1.8rem',
                  padding: 24,
                }}
              >
                Goodspace
                <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 8 }}>
                  {product.category}
                </div>
              </div>
            )}
          </div>

          {/* Product Info & Actions */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
            {product.category && (
              <div>
                <Link
                  to={`/products?category=${encodeURIComponent(product.category)}`}
                  style={{
                    textTransform: 'uppercase',
                    fontSize: '0.78rem',
                    fontWeight: 700,
                    letterSpacing: '0.1em',
                    color: 'var(--primary)',
                    textDecoration: 'none',
                  }}
                >
                  {product.category}
                </Link>
              </div>
            )}

            <h1 style={{ fontSize: 'clamp(1.8rem, 3vw, 2.3rem)', lineHeight: 1.25 }}>
              {product.name}
            </h1>

            {/* Rating Area */}
            {product.rating !== undefined && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <div style={{ display: 'flex', alignItems: 'center', color: 'var(--primary)' }}>
                  {[...Array(5)].map((_, i) => (
                    <Star
                      key={i}
                      size={16}
                      fill={i < Math.round(product.rating) ? 'currentColor' : 'none'}
                      stroke="currentColor"
                    />
                  ))}
                </div>
                <span style={{ fontSize: '0.88rem', fontWeight: 600 }}>
                  {product.rating}
                </span>
                <span style={{ fontSize: '0.82rem', color: 'var(--status-resolved-text)', marginLeft: 8 }}>
                  ● In Stock
                </span>
              </div>
            )}

            {/* Price in INR */}
            <div style={{ fontSize: '1.8rem', fontWeight: 700, color: 'var(--primary)' }}>
              {displayPrice}
            </div>

            {/* Description */}
            <div style={{ borderTop: '1px solid var(--surface-secondary-soft)', paddingTop: 16 }}>
              <p style={{ fontSize: '0.98rem', lineHeight: 1.7, color: 'var(--text-muted)' }}>
                {product.description}
              </p>
            </div>

            {/* Quantity and Add to Cart Button */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 16,
                paddingTop: 10,
                flexWrap: 'wrap',
              }}
            >
              <QuantitySelector value={quantity} onChange={setQuantity} min={1} max={10} />

              <Button
                variant="primary"
                size="lg"
                onClick={handleAddToCart}
                icon={<ShoppingBag size={18} />}
                style={{ flex: 1, minWidth: 200 }}
              >
                Add to Cart
              </Button>
            </div>

            {addedNotice && (
              <div
                style={{
                  padding: '12px 18px',
                  backgroundColor: 'var(--status-resolved-bg)',
                  color: 'var(--status-resolved-text)',
                  borderRadius: 'var(--radius-sm)',
                  fontSize: '0.9rem',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                }}
              >
                <Check size={18} />
                <span>
                  Added {quantity} × <strong>{product.name}</strong> to your shopping cart.
                </span>
              </div>
            )}

            {/* Guarantees */}
            <div
              style={{
                marginTop: 20,
                padding: '20px',
                backgroundColor: '#FFFFFF',
                border: '1px solid var(--surface-secondary-border)',
                borderRadius: 'var(--radius-md)',
                display: 'flex',
                flexDirection: 'column',
                gap: 14,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <Truck size={18} color="var(--primary)" />
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  Complimentary standard insured delivery across India
                </span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <RefreshCw size={18} color="var(--primary)" />
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  30-day effortless returns and replacements via our Support portal
                </span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <ShieldCheck size={18} color="var(--primary)" />
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  Eligible for instant complaint tracking and rapid customer resolution
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
