import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, ShieldCheck, Sparkles, RefreshCw, Layers } from 'lucide-react';
import EmptyState from '../components/EmptyState';
import ProductCard from '../components/ProductCard';
import Button from '../components/Button';
import { productAPI } from '../services/api';

export default function Home() {
  const [featuredProducts, setFeaturedProducts] = useState([]);

  const categories = [
    { name: 'Living Room', count: '10 items' },
    { name: 'Workspace', count: '10 items' },
    { name: 'Kitchen & Dining', count: '10 items' },
    { name: 'Aromatherapy', count: '10 items' },
    { name: 'Lighting', count: '10 items' },
  ];

  useEffect(() => {
    async function loadFeatured() {
      try {
        const data = await productAPI.getProducts();
        if (Array.isArray(data) && data.length > 0) {
          // Select 4 showcase items across categories
          const sample = [
            data.find((p) => p.category === 'Living Room'),
            data.find((p) => p.category === 'Workspace'),
            data.find((p) => p.category === 'Kitchen & Dining'),
            data.find((p) => p.category === 'Lighting'),
          ].filter(Boolean);
          setFeaturedProducts(sample.length > 0 ? sample : data.slice(0, 4));
        }
      } catch (e) {
        setFeaturedProducts([]);
      }
    }

    loadFeatured();
  }, []);

  return (
    <div>
      {/* Hero Section */}
      <section
        style={{
          backgroundColor: 'var(--bg-subtle)',
          paddingTop: '80px',
          paddingBottom: '88px',
          borderBottom: '1px solid var(--surface-secondary-border)',
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        <div className="container" style={{ position: 'relative', zIndex: 2 }}>
          <div style={{ maxWidth: 680 }}>
            <span
              style={{
                display: 'inline-block',
                textTransform: 'uppercase',
                fontSize: '0.78rem',
                fontWeight: 700,
                letterSpacing: '0.12em',
                color: 'var(--primary)',
                marginBottom: 16,
              }}
            >
              Modern Lifestyle Collection
            </span>

            <h1
              style={{
                fontSize: 'clamp(2.4rem, 4.5vw, 3.4rem)',
                fontFamily: 'var(--font-serif)',
                fontWeight: 500,
                lineHeight: 1.15,
                color: 'var(--text-main)',
                marginBottom: 20,
              }}
            >
              Simplicity crafted for mindful everyday living.
            </h1>

            <p
              style={{
                fontSize: '1.05rem',
                color: 'var(--text-muted)',
                marginBottom: 32,
                lineHeight: 1.6,
                maxWidth: 540,
              }}
            >
              Discover curated home and lifestyle essentials crafted with quiet elegance,
              paired with our transparent, AI-assisted resolution service.
            </p>

            <div style={{ display: 'flex', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
              <Link to="/products" className="btn btn-primary btn-lg">
                Explore 50 Products
                <ArrowRight size={18} />
              </Link>
              <Link to="/complaints/new" className="btn btn-secondary btn-lg">
                Customer Support
              </Link>
            </div>
          </div>
        </div>

        {/* Subtle decorative background accent */}
        <div
          style={{
            position: 'absolute',
            right: '-5%',
            top: '10%',
            width: 480,
            height: 480,
            borderRadius: '50%',
            backgroundColor: 'var(--surface-secondary-soft)',
            filter: 'blur(70px)',
            pointerEvents: 'none',
          }}
        />
      </section>

      {/* Brand Introduction Pillars */}
      <section className="section-padding" style={{ backgroundColor: '#FFFFFF' }}>
        <div className="container">
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
              gap: 32,
            }}
          >
            <div style={{ padding: '8px 0' }}>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--primary-soft)',
                  color: 'var(--primary)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: 18,
                }}
              >
                <Sparkles size={22} />
              </div>
              <h3 style={{ fontSize: '1.2rem', marginBottom: 8 }}>Thoughtful Design</h3>
              <p style={{ fontSize: '0.92rem' }}>
                Every item is selected for enduring craftsmanship, balanced proportions, and natural materials.
              </p>
            </div>

            <div style={{ padding: '8px 0' }}>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--primary-soft)',
                  color: 'var(--primary)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: 18,
                }}
              >
                <ShieldCheck size={22} />
              </div>
              <h3 style={{ fontSize: '1.2rem', marginBottom: 8 }}>Guaranteed Resolution</h3>
              <p style={{ fontSize: '0.92rem' }}>
                Full visibility into order lifecycle with direct-to-case customer complaint tracking and instant review.
              </p>
            </div>

            <div style={{ padding: '8px 0' }}>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--primary-soft)',
                  color: 'var(--primary)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: 18,
                }}
              >
                <RefreshCw size={22} />
              </div>
              <h3 style={{ fontSize: '1.2rem', marginBottom: 8 }}>Seamless Returns</h3>
              <p style={{ fontSize: '0.92rem' }}>
                Effortless return and exchange processes with dedicated resolution timelines and real-time updates.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Simple Category Section */}
      <section
        className="section-padding"
        style={{
          backgroundColor: 'var(--bg-primary)',
          borderTop: '1px solid var(--surface-secondary-border)',
        }}
      >
        <div className="container">
          <div style={{ textAlign: 'center', marginBottom: 36 }}>
            <span
              style={{
                textTransform: 'uppercase',
                fontSize: '0.78rem',
                fontWeight: 700,
                letterSpacing: '0.1em',
                color: 'var(--primary)',
              }}
            >
              Browse By Department
            </span>
            <h2 style={{ marginTop: 6 }}>Curated Collections</h2>
          </div>

          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'center',
              gap: 14,
            }}
          >
            {categories.map((cat) => (
              <Link
                key={cat.name}
                to={`/products?category=${encodeURIComponent(cat.name)}`}
                className="card"
                style={{
                  padding: '16px 24px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 12,
                  textDecoration: 'none',
                  color: 'var(--text-main)',
                  borderRadius: 'var(--radius-pill)',
                  backgroundColor: '#FFFFFF',
                  border: '1px solid var(--surface-secondary-border)',
                  transition: 'border-color var(--transition-fast), transform var(--transition-fast)',
                }}
              >
                <Layers size={16} color="var(--primary)" />
                <div style={{ display: 'flex', flexDirection: 'column' }}>
                  <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>{cat.name}</span>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-light)' }}>{cat.count}</span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Featured Products Section */}
      <section className="section-padding" style={{ backgroundColor: '#FFFFFF' }}>
        <div className="container">
          <div
            style={{
              display: 'flex',
              alignItems: 'flex-end',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: 16,
              marginBottom: 32,
            }}
          >
            <div>
              <span
                style={{
                  textTransform: 'uppercase',
                  fontSize: '0.78rem',
                  fontWeight: 700,
                  letterSpacing: '0.1em',
                  color: 'var(--primary)',
                }}
              >
                Selected For You
              </span>
              <h2 style={{ marginTop: 6 }}>Featured Highlights</h2>
            </div>
            <Link to="/products" className="btn btn-ghost btn-sm">
              View all 50 products
              <ArrowRight size={14} />
            </Link>
          </div>

          {featuredProducts.length > 0 ? (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))',
                gap: 28,
              }}
            >
              {featuredProducts.map((prod) => (
                <ProductCard key={prod.id} product={prod} />
              ))}
            </div>
          ) : (
            <EmptyState
              title="No products available"
              description="Our product catalog is currently awaiting synchronization with the inventory backend service."
              actionLabel="Browse Catalog"
              actionLink="/products"
            />
          )}
        </div>
      </section>

      {/* Bottom CTA to explore products */}
      <section
        style={{
          backgroundColor: 'var(--bg-subtle)',
          padding: '64px 0',
          borderTop: '1px solid var(--surface-secondary-border)',
          textAlign: 'center',
        }}
      >
        <div className="container" style={{ maxWidth: 580 }}>
          <h2 style={{ marginBottom: 12 }}>Experience Thoughtful Commerce</h2>
          <p style={{ marginBottom: 24, fontSize: '0.95rem' }}>
            Browse through our minimalist collections or reach out directly if you have any questions regarding your orders.
          </p>
          <div style={{ display: 'flex', justifyContent: 'center', gap: 14 }}>
            <Link to="/products" className="btn btn-primary">
              Discover All 50 Products
            </Link>
            <Link to="/complaints" className="btn btn-outline">
              Help & Support
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
