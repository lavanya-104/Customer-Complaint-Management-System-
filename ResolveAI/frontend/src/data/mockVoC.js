/**
 * Centralized Voice of Customer (VoC) Intelligence for GoodSpace Home & Living CMS
 * 
 * Accurately synthesizes customer feedback, keywords, trending topics, 
 * and operational recommendations across the 5 home collections:
 * 1. Living Room
 * 2. Workspace
 * 3. Kitchen & Dining
 * 4. Aromatherapy
 * 5. Lighting
 */

export const MOCK_VOC_DATA = {
  isSimulated: true, // Clearly indicated demonstration content
  modelDescriptor: 'Simulated VoC NLP Pipeline v0.9 (GoodSpace Home & Living Sandbox)',
  lastAggregated: '2026-10-15T09:30:00Z',

  sentimentSnapshot: {
    netSentimentScore: -0.34, // Scale -1.0 to +1.0
    sentimentTrend: '+0.08 over past 7 days',
    positiveRatio: 18.3,
    neutralRatio: 33.8,
    negativeRatio: 47.9
  },

  frequentKeywords: [
    { text: 'cracked lamp base', weight: 34, sentiment: 'negative', category: 'Product Quality' },
    { text: 'shattered ceramic plates', weight: 31, sentiment: 'negative', category: 'Product Quality' },
    { text: 'furniture delivery delay', weight: 28, sentiment: 'negative', category: 'Delivery' },
    { text: 'duplicate payment debit', weight: 24, sentiment: 'negative', category: 'Payment' },
    { text: 'missed return pickup', weight: 20, sentiment: 'negative', category: 'Returns & Refunds' },
    { text: 'color mismatch in photos', weight: 18, sentiment: 'neutral', category: 'Product Information' },
    { text: 'missing assembly hardware', weight: 16, sentiment: 'negative', category: 'Product Quality' },
    { text: 'dimension discrepancy', weight: 14, sentiment: 'neutral', category: 'Product Information' },
    { text: 'fragile packaging defect', weight: 13, sentiment: 'negative', category: 'Product Quality' },
    { text: 'fast replacement dispatch', weight: 15, sentiment: 'positive', category: 'Customer Service' },
    { text: 'helpful manager escalation', weight: 12, sentiment: 'positive', category: 'Customer Service' },
    { text: 'store credit apology', weight: 10, sentiment: 'positive', category: 'Returns & Refunds' }
  ],

  trendingTopics: [
    {
      id: 'trend-1',
      topic: 'Fragile Lighting & Ceramics Arriving Damaged in Transit',
      mentions: 26,
      changePercent: '+34%',
      urgency: 'Urgent',
      primaryCategory: 'Product Quality',
      summary: 'Customers report hairline fractures and shattered components on Minimalist Desk Lamps and Stoneware Plate Sets due to lack of reinforced honeycomb corner protectors.',
      impactedSKUs: ['Minimalist Desk Lamp', 'Stoneware Dinner Plate Set', 'Ceramic Dinner Set'],
      affectedCollections: ['Lighting', 'Kitchen & Dining'],
      representativeQuote: 'The desk lamp arrived with a cracked base and does not turn on.'
    },
    {
      id: 'trend-2',
      topic: 'Bulky Furniture Freight Transit & Sorting Hub Staging Delays',
      mentions: 19,
      changePercent: '+25%',
      urgency: 'High',
      primaryCategory: 'Delivery',
      summary: 'Express freight shipments for living room armchairs, sectionals, and bookcases are stalling at regional freight cross-docks in "Label Created" state.',
      impactedSKUs: ['Bouclé Accent Chair', 'Modular Sectional Sofa', 'Wooden Bookcase'],
      affectedCollections: ['Living Room'],
      representativeQuote: 'Tracking has been stuck on Label Created for 9 days for the Bouclé Accent Chair.'
    },
    {
      id: 'trend-3',
      topic: 'Cart Latency Duplicate Pre-Authorization Holds',
      mentions: 13,
      changePercent: '+18%',
      urgency: 'Urgent',
      primaryCategory: 'Payment',
      summary: 'Customers tapping "Place Order" during temporary payment network delays experience twin card debits without twin order creation.',
      impactedSKUs: ['Checkout Gateway (Storewide)'],
      affectedCollections: ['Living Room', 'Workspace', 'Kitchen & Dining'],
      representativeQuote: 'Banking app shows two identical debits for the wooden bookcase order.'
    },
    {
      id: 'trend-4',
      topic: 'Dimension Discrepancies & Studio Color Calibration Mismatches',
      mentions: 11,
      changePercent: '-8%',
      urgency: 'Medium',
      primaryCategory: 'Product Information',
      summary: 'Customer disputes regarding standing desk depth variances (1.5" discrepancy) and dye lot variations between product studio photography and delivered textiles.',
      impactedSKUs: ['Solid Oak Dual-Tier Standing Desk', 'Linen Throw Pillow Trio'],
      affectedCollections: ['Workspace', 'Living Room'],
      representativeQuote: 'Depth is 28.5 inches rather than 30 inches; does not fit dual-monitor clamp.'
    }
  ],

  dissatisfactionPatterns: [
    {
      driver: 'Inadequate Cushioning for Ceramic & Glass Goods',
      complaintShare: '31.0%',
      frictionPoint: 'Single-ply bubble wrap fails to protect ceramic bases (Minimalist Desk Lamp) and stoneware plates during parcel drops.',
      recommendedAction: 'Mandate custom 2-ply honeycomb cardboard inserts and edge caps for all Lighting and Kitchen & Dining fragile SKUs.'
    },
    {
      driver: 'Over-Promised Freight Delivery Timelines',
      complaintShare: '26.8%',
      frictionPoint: 'Checkout quotes 2-3 business days for bulky armchairs and sofas, whereas freight LTL carriers require 5-7 days transit.',
      recommendedAction: 'Dynamically calibrate checkout delivery estimates based on SKU weight class and freight carrier real-time transit times.'
    },
    {
      driver: 'Courier No-Shows for Heavy Bulky Returns',
      complaintShare: '14.1%',
      frictionPoint: 'Customers waiting for scheduled home pickup of area rugs and furniture experience missed courier windows with no advance notice.',
      recommendedAction: 'Integrate automated courier pickup SMS confirmation and automated rebooking fallback.'
    }
  ],

  aiExecutiveSummary: {
    headline: 'Transit impact packaging for fragile lighting/ceramics and freight delivery lag drive 57% of GoodSpace customer escalations.',
    synthesis: 'GoodSpace customer sentiment shows high satisfaction with design and material quality once delivered intact (averaging 4.7/5 stars on undamaged items). However, 57% of escalated complaints stem from two friction points: fragile ceramic bases and stoneware plates suffering impact fractures during delivery, and bulky living room furniture freight delays. Implementing custom honeycomb packaging inserts for Lighting and Kitchen & Dining, alongside dynamic freight SLAs at checkout, is projected to reduce high-priority complaints by 44%.',
    confidenceScore: 0.94,
    clusterCount: 4,
    analyzedDocumentsCount: 142
  }
};
