export const APP_INFO = {
  name: 'ResolveAI',
  ecosystem: 'GoodSpace Ecosystem',
  descriptor: 'Complaint Intelligence Platform',
  tagline: 'Turning complaints into solutions.',
  version: '1.0.0',
};

export const COMPLAINT_STATUSES = [
  'Open',
  'In Progress',
  'Escalated',
  'Resolved',
  'Closed'
];

export const COMPLAINT_CATEGORIES = [
  'Delivery',
  'Refund',
  'Payment',
  'Product Quality',
  'Order Cancellation',
  'Customer Support',
  'Other'
];

export const COMPLAINT_PRIORITIES = [
  'Urgent',
  'High',
  'Medium',
  'Low'
];

export const SENTIMENTS = [
  'Negative',
  'Neutral',
  'Positive'
];

export const STATUS_COLORS = {
  'Open': {
    bg: 'bg-rose-50',
    text: 'text-rose-700',
    border: 'border-rose-200',
    dot: 'bg-rose-500',
  },
  'In Progress': {
    bg: 'bg-amber-50',
    text: 'text-amber-700',
    border: 'border-amber-200',
    dot: 'bg-amber-500',
  },
  'Escalated': {
    bg: 'bg-purple-50',
    text: 'text-purple-700',
    border: 'border-purple-200',
    dot: 'bg-purple-600',
  },
  'Resolved': {
    bg: 'bg-emerald-50',
    text: 'text-emerald-700',
    border: 'border-emerald-200',
    dot: 'bg-emerald-500',
  },
  'Closed': {
    bg: 'bg-gray-100',
    text: 'text-gray-700',
    border: 'border-gray-200',
    dot: 'bg-gray-400',
  },
};

export const PRIORITY_COLORS = {
  'Urgent': {
    bg: 'bg-red-100',
    text: 'text-red-800',
    border: 'border-red-300',
    badge: 'bg-red-600 text-white',
  },
  'High': {
    bg: 'bg-orange-50',
    text: 'text-orange-700',
    border: 'border-orange-200',
    badge: 'bg-orange-500 text-white',
  },
  'Medium': {
    bg: 'bg-blue-50',
    text: 'text-blue-700',
    border: 'border-blue-200',
    badge: 'bg-blue-500 text-white',
  },
  'Low': {
    bg: 'bg-slate-50',
    text: 'text-slate-600',
    border: 'border-slate-200',
    badge: 'bg-slate-400 text-white',
  },
};

export const SENTIMENT_COLORS = {
  'Negative': {
    bg: 'bg-rose-50',
    text: 'text-rose-700',
    border: 'border-rose-200',
    color: '#E11D48',
  },
  'Neutral': {
    bg: 'bg-gray-50',
    text: 'text-gray-600',
    border: 'border-gray-200',
    color: '#6B7280',
  },
  'Positive': {
    bg: 'bg-emerald-50',
    text: 'text-emerald-700',
    border: 'border-emerald-200',
    color: '#10B981',
  },
};

export const CATEGORY_COLORS = {
  'Delivery': '#3B82F6',
  'Refund': '#A04668',
  'Payment': '#8B5CF6',
  'Product Quality': '#F59E0B',
  'Order Cancellation': '#EF4444',
  'Customer Support': '#10B981',
  'Other': '#6B7280',
};

export const GOODSPACE_COLLECTIONS = [
  'Living Room',
  'Workspace',
  'Kitchen & Dining',
  'Aromatherapy',
  'Lighting'
];

export const COLLECTION_COLORS = {
  'Living Room': '#A04668',
  'Workspace': '#BC8DA0',
  'Kitchen & Dining': '#3B82F6',
  'Aromatherapy': '#10B981',
  'Lighting': '#F59E0B'
};
