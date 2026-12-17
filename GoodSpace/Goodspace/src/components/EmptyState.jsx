import React from 'react';
import { PackageOpen } from 'lucide-react';
import Button from './Button';

export default function EmptyState({
  icon: Icon = PackageOpen,
  title = 'No data available',
  description = 'There are no records to display at this time.',
  actionLabel,
  onAction,
  actionLink,
  className = '',
}) {
  return (
    <div
      className={`card ${className}`}
      style={{
        textAlign: 'center',
        padding: '56px 24px',
        maxWidth: 580,
        margin: '24px auto',
        backgroundColor: '#FFFFFF',
        border: '1px solid var(--surface-secondary-border)',
        borderRadius: 'var(--radius-lg)',
      }}
    >
      <div
        style={{
          width: 64,
          height: 64,
          borderRadius: '50%',
          backgroundColor: 'var(--bg-subtle)',
          color: 'var(--primary)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          margin: '0 auto 20px',
        }}
      >
        <Icon size={30} strokeWidth={1.75} />
      </div>

      <h3
        style={{
          fontSize: '1.25rem',
          fontFamily: 'var(--font-serif)',
          color: 'var(--text-main)',
          marginBottom: 8,
          fontWeight: 600,
        }}
      >
        {title}
      </h3>

      <p
        style={{
          color: 'var(--text-muted)',
          fontSize: '0.92rem',
          maxWidth: 420,
          margin: '0 auto 24px',
          lineHeight: 1.6,
        }}
      >
        {description}
      </p>

      {(actionLabel && (onAction || actionLink)) && (
        <div>
          {actionLink ? (
            <a href={actionLink} className="btn btn-primary btn-sm">
              {actionLabel}
            </a>
          ) : (
            <Button variant="primary" size="sm" onClick={onAction}>
              {actionLabel}
            </Button>
          )}
        </div>
      )}
    </div>
  );
}
