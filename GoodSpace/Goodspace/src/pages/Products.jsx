import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { PackageSearch, RefreshCw } from 'lucide-react';
import ProductCard from '../components/ProductCard';
import EmptyState from '../components/EmptyState';
import SearchBar from '../components/SearchBar';
import FilterDropdown from '../components/FilterDropdown';
import LoadingState from '../components/LoadingState';
import { productAPI } from '../services/api';

export default function Products() {
  const [searchParams, setSearchParams] = useSearchParams();
  const categoryParam = searchParams.get('category') || '';

  const [products, setProducts] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState(categoryParam);
  const [selectedSort, setSelectedSort] = useState('newest');

  const categories = [
    { value: 'Living Room', label: 'Living Room' },
    { value: 'Workspace', label: 'Workspace' },
    { value: 'Kitchen & Dining', label: 'Kitchen & Dining' },
    { value: 'Aromatherapy', label: 'Aromatherapy' },
    { value: 'Lighting', label: 'Lighting' },
  ];

  const sortOptions = [
    { value: 'newest', label: 'Featured / Newest' },
    { value: 'price_asc', label: 'Price: Low to High' },
    { value: 'price_desc', label: 'Price: High to Low' },
    { value: 'rating', label: 'Customer Rating' },
  ];

  // Synchronize state when URL query parameter changes (e.g. from nav clicks)
  useEffect(() => {
    setSelectedCategory(categoryParam);
  }, [categoryParam]);

  useEffect(() => {
    async function loadProducts() {
      setIsLoading(true);
      try {
        const data = await productAPI.getProducts({
          search: searchQuery,
          category: selectedCategory,
          sort: selectedSort,
        });
        if (Array.isArray(data)) {
          setProducts(data);
        }
      } catch (err) {
        console.error('Failed to load products:', err);
        setProducts([]);
      } finally {
        setIsLoading(false);
      }
    }

    loadProducts();
  }, [searchQuery, selectedCategory, selectedSort]);

  const handleCategoryChange = (val) => {
    setSelectedCategory(val);
    const newParams = new URLSearchParams(searchParams);
    if (val) {
      newParams.set('category', val);
    } else {
      newParams.delete('category');
    }
    setSearchParams(newParams);
  };

  const handleResetFilters = () => {
    setSearchQuery('');
    setSelectedCategory('');
    setSelectedSort('newest');
    setSearchParams({});
  };

  return (
    <div className="page-wrapper">
      <div className="container">
        {/* Page Header */}
        <div className="page-header">
          <div className="page-header-actions">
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
                Curated Catalogue
              </span>
              <h1 style={{ marginTop: 4 }}>
                {selectedCategory ? selectedCategory : 'All Products'}
              </h1>
              <p className="subtitle">
                {selectedCategory
                  ? `Showing 10 handcrafted essentials in ${selectedCategory}.`
                  : 'Explore our complete collection of 50 mindful lifestyle essentials.'}
              </p>
            </div>

            <div style={{ fontSize: '0.9rem', color: 'var(--text-light)', alignSelf: 'flex-end' }}>
              <strong>{products.length}</strong> {products.length === 1 ? 'item' : 'items'} found
            </div>
          </div>
        </div>

        {/* Filters and Search Bar UI */}
        <div
          className="card"
          style={{
            marginBottom: 32,
            padding: '16px 20px',
            backgroundColor: '#FFFFFF',
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 16,
          }}
        >
          {/* Search bar */}
          <SearchBar
            value={searchQuery}
            onChange={setSearchQuery}
            onClear={() => setSearchQuery('')}
            placeholder="Search by name, description, material..."
          />

          {/* Filters & Sorting */}
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              alignItems: 'center',
              gap: 14,
            }}
          >
            <FilterDropdown
              label="Category"
              value={selectedCategory}
              onChange={handleCategoryChange}
              options={categories}
              placeholder="All Categories"
            />

            <FilterDropdown
              label="Sort by"
              value={selectedSort}
              onChange={setSelectedSort}
              options={sortOptions}
              placeholder="Default"
            />

            {(searchQuery || selectedCategory) && (
              <button
                type="button"
                onClick={handleResetFilters}
                className="btn btn-ghost btn-sm"
                style={{ fontSize: '0.82rem', color: 'var(--text-light)' }}
              >
                <RefreshCw size={12} />
                Reset Filters
              </button>
            )}
          </div>
        </div>

        {/* Dynamic Product Grid / Loading / Empty State */}
        {isLoading ? (
          <LoadingState count={6} />
        ) : products && products.length > 0 ? (
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))',
              gap: 28,
            }}
          >
            {products.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        ) : (
          <EmptyState
            icon={PackageSearch}
            title="No products available"
            description={
              searchQuery || selectedCategory
                ? 'No items matched your current search filters. Try clearing your search or category filter.'
                : 'There are currently no products available in the catalog.'
            }
            actionLabel="Reset Filters"
            onAction={handleResetFilters}
          />
        )}
      </div>
    </div>
  );
}
