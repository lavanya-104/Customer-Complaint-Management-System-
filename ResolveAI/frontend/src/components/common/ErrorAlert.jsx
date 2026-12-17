import React from 'react';
import { AlertCircle, RefreshCw } from 'lucide-react';
import Button from './Button';

export default function ErrorAlert({
  title = 'Something went wrong',
  message = 'Failed to load records from ResolveAI service.',
  onRetry,
}) {
  return (
    <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 flex items-start space-x-3 my-4">
      <AlertCircle className="w-5 h-5 text-rose-600 shrink-0 mt-0.5" />
      <div className="flex-1">
        <h4 className="text-sm font-semibold text-rose-900">{title}</h4>
        <p className="text-xs text-rose-700 mt-0.5">{message}</p>
        {onRetry && (
          <div className="mt-3">
            <Button
              variant="outline"
              size="sm"
              icon={RefreshCw}
              onClick={onRetry}
              className="bg-white border-rose-300 text-rose-800 hover:bg-rose-100"
            >
              Retry Request
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}
