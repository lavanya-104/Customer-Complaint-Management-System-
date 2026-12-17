import React from 'react';
import { Minus, Plus } from 'lucide-react';

export default function QuantitySelector({
  value = 1,
  onChange,
  min = 1,
  max = 99,
  disabled = false,
  className = '',
}) {
  const handleDecrement = () => {
    if (value > min && onChange) {
      onChange(value - 1);
    }
  };

  const handleIncrement = () => {
    if (value < max && onChange) {
      onChange(value + 1);
    }
  };

  return (
    <div
      className={`quantity-selector ${className}`}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        border: '1px solid var(--surface-secondary-border)',
        borderRadius: 'var(--radius-sm)',
        backgroundColor: '#FFFFFF',
        overflow: 'hidden',
        height: 38,
      }}
    >
      <button
        type="button"
        onClick={handleDecrement}
        disabled={disabled || value <= min}
        aria-label="Decrease quantity"
        style={{
          width: 36,
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: value <= min ? 'var(--text-light)' : 'var(--text-main)',
          cursor: value <= min ? 'not-allowed' : 'pointer',
          background: 'transparent',
          borderRight: '1px solid var(--surface-secondary-border)',
          transition: 'background var(--transition-fast)',
        }}
      >
        <Minus size={14} />
      </button>

      <span
        style={{
          minWidth: 40,
          textAlign: 'center',
          fontSize: '0.9rem',
          fontWeight: 600,
          userSelect: 'none',
        }}
      >
        {value}
      </span>

      <button
        type="button"
        onClick={handleIncrement}
        disabled={disabled || value >= max}
        aria-label="Increase quantity"
        style={{
          width: 36,
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: value >= max ? 'var(--text-light)' : 'var(--text-main)',
          cursor: value >= max ? 'not-allowed' : 'pointer',
          background: 'transparent',
          borderLeft: '1px solid var(--surface-secondary-border)',
          transition: 'background var(--transition-fast)',
        }}
      >
        <Plus size={14} />
      </button>
    </div>
  );
}
