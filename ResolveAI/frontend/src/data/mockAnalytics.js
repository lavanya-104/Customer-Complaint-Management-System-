/**
 * Centralized Mock Analytics Dataset for GoodSpace Home & Living CMS
 * 
 * Accurately models complaint volume, resolution metrics, sentiment, 
 * category breakdowns, and collection-level intelligence:
 * 1. Living Room
 * 2. Workspace
 * 3. Kitchen & Dining
 * 4. Aromatherapy
 * 5. Lighting
 */

export const MOCK_ANALYTICS = {
  kpis: {
    totalComplaints: 142,
    pendingComplaints: 28,
    resolvedComplaints: 114,
    highPriorityComplaints: 19,
    resolutionRate: 80.3, // percentage
    avgResolutionTimeHours: 4.8, // hours
    prevWeekComparison: {
      totalChange: '+6.2%',
      pendingChange: '-12.5%',
      resolvedChange: '+14.1%',
      resolutionRateChange: '+3.4%',
      avgTimeChange: '-1.2 hrs'
    }
  },

  volumeTrends: [
    { date: 'Oct 01', received: 8, resolved: 7 },
    { date: 'Oct 02', received: 11, resolved: 9 },
    { date: 'Oct 03', received: 14, resolved: 12 },
    { date: 'Oct 04', received: 9, resolved: 10 },
    { date: 'Oct 05', received: 6, resolved: 8 },
    { date: 'Oct 06', received: 7, resolved: 6 },
    { date: 'Oct 07', received: 12, resolved: 11 },
    { date: 'Oct 08', received: 15, resolved: 13 },
    { date: 'Oct 09', received: 10, resolved: 9 },
    { date: 'Oct 10', received: 8, resolved: 8 },
    { date: 'Oct 11', received: 13, resolved: 11 },
    { date: 'Oct 12', received: 9, resolved: 10 },
    { date: 'Oct 13', received: 11, resolved: 12 },
    { date: 'Oct 14', received: 12, resolved: 10 },
    { date: 'Oct 15', received: 7, resolved: 5 }
  ],

  sentimentDistribution: [
    { name: 'Negative', value: 68, color: '#E11D48', percentage: 47.9 },
    { name: 'Neutral', value: 48, color: '#6B7280', percentage: 33.8 },
    { name: 'Positive', value: 26, color: '#10B981', percentage: 18.3 }
  ],

  // GoodSpace Core Complaint Categories
  categoryDistribution: [
    { category: 'Product Quality', count: 44, resolved: 33, pending: 11, percentage: 31.0, fill: '#A04668' },
    { category: 'Delivery', count: 38, resolved: 31, pending: 7, percentage: 26.8, fill: '#3B82F6' },
    { category: 'Payment', count: 22, resolved: 18, pending: 4, percentage: 15.5, fill: '#8B5CF6' },
    { category: 'Returns & Refunds', count: 20, resolved: 17, pending: 3, percentage: 14.1, fill: '#F59E0B' },
    { category: 'Customer Service', count: 12, resolved: 10, pending: 2, percentage: 8.5, fill: '#10B981' },
    { category: 'Other', count: 6, resolved: 5, pending: 1, percentage: 4.1, fill: '#6B7280' }
  ],

  // GoodSpace Storefront 5 Collections Breakdown
  collectionDistribution: [
    { collection: 'Living Room', count: 42, resolved: 34, pending: 8, percentage: 29.6, fill: '#A04668' },
    { collection: 'Kitchen & Dining', count: 35, resolved: 29, pending: 6, percentage: 24.6, fill: '#3B82F6' },
    { collection: 'Workspace', count: 26, resolved: 21, pending: 5, percentage: 18.3, fill: '#BC8DA0' },
    { collection: 'Lighting', count: 24, resolved: 18, pending: 6, percentage: 16.9, fill: '#F59E0B' },
    { collection: 'Aromatherapy', count: 15, resolved: 12, pending: 3, percentage: 10.6, fill: '#10B981' }
  ],

  statusDistribution: [
    { name: 'Open', value: 14, fill: '#EF4444' },
    { name: 'In Progress', value: 10, fill: '#F59E0B' },
    { name: 'Escalated', value: 4, fill: '#8B5CF6' },
    { name: 'Resolved', value: 92, fill: '#10B981' },
    { name: 'Closed', value: 22, fill: '#6B7280' }
  ],

  resolutionPerformance: [
    { category: 'Product Quality', avgHours: 6.8, targetHours: 8.0 },
    { category: 'Delivery', avgHours: 5.2, targetHours: 6.0 },
    { category: 'Payment', avgHours: 2.1, targetHours: 3.0 },
    { category: 'Returns & Refunds', avgHours: 4.2, targetHours: 4.0 },
    { category: 'Customer Service', avgHours: 1.6, targetHours: 2.0 },
    { category: 'Other', avgHours: 1.2, targetHours: 1.5 }
  ],

  repeatPatterns: [
    {
      issue: 'Ceramic & Lamp Base Transit Impact (Insufficient Crating & Bubble Spacers)',
      category: 'Product Quality',
      collection: 'Lighting & Kitchen',
      occurrences: 22,
      riskLevel: 'Critical',
      impactedRevenue: '₹5,32,000'
    },
    {
      issue: 'Freight Carrier Staging Lag for Bulky Living Room Furniture',
      category: 'Delivery',
      collection: 'Living Room',
      occurrences: 17,
      riskLevel: 'High',
      impactedRevenue: '₹6,50,000'
    },
    {
      issue: 'Payment Gateway Double Pre-Auth on High-Latency Checkout Clicks',
      category: 'Payment',
      collection: 'Storewide',
      occurrences: 12,
      riskLevel: 'Critical',
      impactedRevenue: '₹2,72,000'
    },
    {
      issue: 'Missed Heavy Goods Courier Return Pickups (Area Rugs & Sectionals)',
      category: 'Returns & Refunds',
      collection: 'Living Room',
      occurrences: 9,
      riskLevel: 'Medium',
      impactedRevenue: '₹2,03,000'
    },
    {
      issue: 'Ergonomic Office Chair Tilt Lock & Pneumatic Cylinder Defect',
      category: 'Product Quality',
      collection: 'Workspace',
      occurrences: 6,
      riskLevel: 'Medium',
      impactedRevenue: '₹1,32,000'
    }
  ]
};
