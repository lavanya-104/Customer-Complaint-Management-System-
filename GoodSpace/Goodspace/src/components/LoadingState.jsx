import React from 'react';

export default function LoadingState({
  message = 'Loading data...',
  type = 'skeleton', // 'skeleton' | 'spinner'
  count = 3,
}) {
  if (type === 'spinner') {
    return (
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '64px 24px',
          gap: 16,
        }}
      >
        <div
          style={{
            width: 38,
            height: 38,
            border: '3px solid var(--surface-secondary-soft)',
            borderTopColor: 'var(--primary)',
            borderRadius: '50%',
            animation: 'spin 0.8s linear infinite',
          }}
        />
        <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>{message}</p>
        <style>{`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}</style>
      </div>
    );
  }

  // Skeleton grid layout
  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))',
        gap: 24,
        margin: '24px 0',
      }}
    >
      {Array.from({ length: count }).map((_, i) => (
        <div
          key={i}
          className="card"
          style={{
            minHeight: 280,
            display: 'flex',
            flexDirection: 'column',
            gap: 14,
            padding: 16,
            backgroundColor: '#FFFFFF',
          }}
        >
          <div
            style={{
              height: 180,
              backgroundColor: 'var(--bg-subtle)',
              borderRadius: 'var(--radius-sm)',
              opacity: 0.6,
              animation: 'pulse 1.5s ease-in-out infinite',
            }}
          />
          <div
            style={{
              height: 16,
              width: '65%',
              backgroundColor: 'var(--bg-subtle)',
              borderRadius: 4,
              opacity: 0.6,
            }}
          />
          <div
            style={{
              height: 14,
              width: '40%',
              backgroundColor: 'var(--bg-subtle)',
              borderRadius: 4,
              opacity: 0.4,
            }}
          />
        </div>
      ))}
      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 0.4; }
          50% { opacity: 0.8; }
        }
      `}</style>
    </div>
  );
}
