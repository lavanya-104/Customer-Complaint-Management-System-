import React from 'react';

export default function LoadingSpinner({ message = 'Loading ResolveAI data...', size = 'md' }) {
  const sizeMap = {
    sm: 'w-5 h-5 border-2',
    md: 'w-8 h-8 border-3',
    lg: 'w-12 h-12 border-4',
  };

  return (
    <div className="flex flex-col items-center justify-center p-8 space-y-3">
      <div
        className={`${sizeMap[size]} rounded-full border-lavender border-t-berry animate-spin`}
      />
      {message && (
        <p className="text-xs font-medium text-gray-500 animate-pulse">{message}</p>
      )}
    </div>
  );
}
