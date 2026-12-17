import React from 'react';
import { Search, X } from 'lucide-react';

export default function SearchBar({
  value = '',
  onChange,
  onClear,
  placeholder = 'Search products, orders, or complaints...',
  className = '',
}) {
  return (
    <div
      className={`search-bar-wrapper ${className}`}
      style={{
        position: 'relative',
        display: 'flex',
        alignItems: 'center',
        width: '100%',
        maxWidth: 420,
      }}
    >
      <span
        style={{
          position: 'absolute',
          left: 14,
          color: 'var(--text-light)',
          display: 'flex',
          alignItems: 'center',
          pointerEvents: 'none',
        }}
      >
        <Search size={18} strokeWidth={2} />
      </span>

      <input
        type="text"
        value={value}
        onChange={(e) => onChange && onChange(e.target.value)}
        placeholder={placeholder}
        className="input-field"
        style={{
          paddingLeft: 42,
          paddingRight: value ? 38 : 14,
          height: 42,
          borderRadius: 'var(--radius-sm)',
          fontSize: '0.9rem',
          backgroundColor: '#FFFFFF',
        }}
      />

      {value && (
        <button
          type="button"
          onClick={() => (onClear ? onClear() : onChange && onChange(''))}
          style={{
            position: 'absolute',
            right: 12,
            background: 'none',
            border: 'none',
            color: 'var(--text-light)',
            cursor: 'pointer',
            padding: 4,
            display: 'flex',
            alignItems: 'center',
          }}
          title="Clear search"
        >
          <X size={16} />
        </button>
      )}
    </div>
  );
}
