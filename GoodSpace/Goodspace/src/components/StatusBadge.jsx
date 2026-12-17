import React from 'react';
import { Clock, CheckCircle2, AlertCircle, RefreshCw, XCircle } from 'lucide-react';

export default function StatusBadge({ status = 'Pending', className = '' }) {
  const normStatus = (status || '').toLowerCase().trim();

  let badgeClass = 'badge-neutral';
  let Icon = Clock;
  let label = status;

  if (normStatus.includes('submit') || normStatus.includes('pending') || normStatus.includes('ordered')) {
    badgeClass = 'badge-pending';
    Icon = Clock;
    label = status || 'Pending';
  } else if (normStatus.includes('review') || normStatus.includes('investigat')) {
    badgeClass = 'badge-review';
    Icon = AlertCircle;
    label = status || 'Under Review';
  } else if (normStatus.includes('progress') || normStatus.includes('shipped') || normStatus.includes('confirmed')) {
    badgeClass = 'badge-progress';
    Icon = RefreshCw;
    label = status || 'In Progress';
  } else if (normStatus.includes('resolve') || normStatus.includes('deliver') || normStatus.includes('completed')) {
    badgeClass = 'badge-resolved';
    Icon = CheckCircle2;
    label = status || 'Resolved';
  } else if (normStatus.includes('cancel') || normStatus.includes('reject')) {
    badgeClass = 'badge-neutral';
    Icon = XCircle;
    label = status || 'Cancelled';
  }

  return (
    <span className={`badge ${badgeClass} ${className}`}>
      <Icon size={12} strokeWidth={2.5} />
      <span>{label}</span>
    </span>
  );
}
