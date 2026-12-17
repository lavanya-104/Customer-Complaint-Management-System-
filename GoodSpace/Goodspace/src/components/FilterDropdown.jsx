import React from 'react';
import { ChevronDown } from 'lucide-react';

export default function FilterDropdown({
  label,
  value,
  onChange,
  options = [],
  placeholder = 'All',
  className = '',
}) {
  return (
    <div
      className={`filter-dropdown ${className}`}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 8,
      }}
    >
      {label && (
        <span
          style={{
            fontSize: '0.85rem',
            fontWeight: 600,
            color: 'var(--text-muted)',
            whiteSpace: 'nowrap',
          }}
        >
          {label}:
        </span>
      )}

      <div style={{ position: 'relative', minWidth: 140 }}>
        <select
          value={value}
          onChange={(e) => onChange && onChange(e.target.value)}
          className="select-field"
          style={{
            appearance: 'none',
            paddingRight: 32,
            height: 40,
            paddingTop: 8,
            paddingBottom: 8,
            fontSize: '0.88rem',
            backgroundColor: '#FFFFFF',
            cursor: 'pointer',
          }}
        >
          {placeholder && <option value="">{placeholder}</option>}
          {options.map((opt) => {
            const optVal = typeof opt === 'object' ? opt.value : opt;
            const optLabel = typeof opt === 'object' ? opt.label : opt;
            return (
              <option key={optVal} value={optVal}>
                {optLabel}
              </option>
            );
          })}
        </select>
        <ChevronDown
          size={16}
          style={{
            position: 'absolute',
            right: 10,
            top: '50%',
            transform: 'translateY(-50%)',
            pointerEvents: 'none',
            color: 'var(--text-light)',
          }}
        />
      </div>
    </div>
  );
}
