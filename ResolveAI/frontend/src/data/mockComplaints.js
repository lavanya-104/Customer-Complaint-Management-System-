/**
 * Centralized Mock Complaints Dataset for GoodSpace Home & Living CMS
 * 
 * Fully aligned with GoodSpace product collections:
 * 1. Living Room
 * 2. Workspace
 * 3. Kitchen & Dining
 * 4. Aromatherapy
 * 5. Lighting
 */

export const MOCK_COMPLAINTS = [
  // =========================================================================
  // CASE 1 (SECTION 6 BENCHMARK): CMP00124 - Ishaan Rao
  // =========================================================================
  {
    id: 'CMP00124',
    complaint_id: 'CMP00124',
    customerId: 'CUST-1009',
    customer_id: 'CUST-1009',
    customerName: 'Ishaan Rao',
    customer_name: 'Ishaan Rao',
    customerEmail: 'ishaan.rao@example.com',
    customer_email: 'ishaan.rao@example.com',
    orderId: 'ORD-GS-8821',
    order_id: 'ORD-GS-8821',
    productId: 'prod-lt-03',
    product_id: 'prod-lt-03',
    productName: 'Minimalist Desk Lamp',
    product_name: 'Minimalist Desk Lamp',
    collection: 'Lighting',
    product_category: 'Lighting',
    complaintText: 'The desk lamp arrived with a cracked base and does not turn on.',
    complaint_text: 'The desk lamp arrived with a cracked base and does not turn on.',
    category: 'Product Quality',
    sentiment: 'Negative',
    priority: 'High',
    status: 'Open',
    resolution: '',
    createdTimestamp: '2026-10-15T09:15:00Z',
    created_at: '2026-10-15T09:15:00Z',
    updatedTimestamp: '2026-10-15T09:15:00Z',
    updated_at: '2026-10-15T09:15:00Z',
    assignedTo: 'Ananya Mehta (Senior Triage)',
    internalNotes: [
      {
        id: 'note-124-1',
        author: 'Ananya Mehta',
        text: 'Reviewing attached photo proof; hairline fracture across cast-ceramic stabilizing base has severed internal low-voltage wiring. Requesting zero-cost warranty swap authorization.',
        timestamp: '2026-10-15T09:30:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true, // Clearly indicated demonstration prediction
      modelDescriptor: 'Simulated KNN/CBR Triage Pipeline (Demonstration Sandbox)',
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.96,
      sentimentScore: -0.88,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Minimalist Desk Lamp', type: 'PRODUCT' },
        { text: 'Lighting', type: 'COLLECTION' },
        { text: 'Cracked base', type: 'ISSUE' },
        { text: 'Does not turn on', type: 'DEFECT' }
      ],
      keywords: ['cracked base', 'does not turn on', 'lighting defect', 'damaged lamp', 'replacement required'],
      similarComplaints: ['CMP-2026-8803', 'CMP-2026-8818'],
      similar_cases: ['CMP-2026-8803', 'CMP-2026-8818'],
      recommendedResolution: 'Request evidence of the damage and verify replacement eligibility. If the damage is confirmed and the order meets the replacement policy, recommend a replacement.',
      recommended_resolution: 'Request evidence of the damage and verify replacement eligibility. If the damage is confirmed and the order meets the replacement policy, recommend a replacement.',
      rootCauseCluster: 'Fragile Ceramic Base Transit Impact',
      summary: 'Minimalist Desk Lamp arrived with cracked ceramic base and electrical failure; customer requests replacement.'
    }
  },

  // =========================================================================
  // CASE 2: CMP-2026-8801 - Aarav Sharma (Living Room / Delivery Delay)
  // =========================================================================
  {
    id: 'CMP-2026-8801',
    complaint_id: 'CMP-2026-8801',
    customerId: 'CUST-1001',
    customer_id: 'CUST-1001',
    customerName: 'Aarav Sharma',
    customer_name: 'Aarav Sharma',
    customerEmail: 'aarav.sharma@example.com',
    customer_email: 'aarav.sharma@example.com',
    orderId: 'ORD-GS-9842',
    order_id: 'ORD-GS-9842',
    productId: 'prod-lr-01',
    product_id: 'prod-lr-01',
    productName: 'Bouclé Accent Chair — Ivory',
    product_name: 'Bouclé Accent Chair — Ivory',
    collection: 'Living Room',
    product_category: 'Living Room',
    complaintText: 'I placed an order for the Bouclé Accent Chair 9 days ago with 2-day express freight paid. The tracking number has been stuck on "Label Created" in the Midwest sorting hub. I need this urgently for guests arriving Friday, or please refund immediately!',
    complaint_text: 'I placed an order for the Bouclé Accent Chair 9 days ago with 2-day express freight paid. The tracking number has been stuck on "Label Created" in the Midwest sorting hub. I need this urgently for guests arriving Friday, or please refund immediately!',
    category: 'Delivery',
    sentiment: 'Negative',
    priority: 'High',
    status: 'In Progress',
    resolution: 'Carrier re-routed replacement shipment via express freight; ₹1,500 shipping surcharge refunded.',
    createdTimestamp: '2026-10-15T08:30:00Z',
    created_at: '2026-10-15T08:30:00Z',
    updatedTimestamp: '2026-10-15T10:15:00Z',
    updated_at: '2026-10-15T10:15:00Z',
    assignedTo: 'Ananya Mehta (Senior Triage)',
    internalNotes: [
      {
        id: 'note-1',
        author: 'Ananya Mehta',
        text: 'Checked tracking with carrier hub 44; bulky armchair pallet misrouted in sorting staging. Dispatched replacement unit directly from Columbus warehouse.',
        timestamp: '2026-10-15T09:12:00Z'
      },
      {
        id: 'note-2',
        author: 'Ananya Mehta',
        text: 'Credited ₹1,500 freight surcharge back to customer payment card.',
        timestamp: '2026-10-15T10:15:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Delivery',
      confidenceScore: 0.94,
      sentimentScore: -0.82,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Bouclé Accent Chair', type: 'PRODUCT' },
        { text: 'Living Room', type: 'COLLECTION' },
        { text: '2-day express freight', type: 'SERVICE_LEVEL' },
        { text: 'Friday', type: 'DATE_CONSTRAINT' }
      ],
      keywords: ['delayed delivery', 'express freight', 'label created', 'living room furniture'],
      similarComplaints: ['CMP-2026-8808', 'CMP-2026-8817'],
      similar_cases: ['CMP-2026-8808', 'CMP-2026-8817'],
      recommendedResolution: 'Issue express reshipment immediately from closest warehouse and proactively credit express shipping fees.',
      recommended_resolution: 'Issue express reshipment immediately from closest warehouse and proactively credit express shipping fees.',
      rootCauseCluster: 'Bulky Furniture Carrier Hub Staging Lag',
      summary: 'Express chair delivery delayed 9 days due to freight pallet bottleneck; customer facing hard Friday deadline.'
    }
  },

  // =========================================================================
  // CASE 3: CMP-2026-8802 - Ananya Patel (Living Room / Payment Duplicate)
  // =========================================================================
  {
    id: 'CMP-2026-8802',
    complaint_id: 'CMP-2026-8802',
    customerId: 'CUST-1002',
    customer_id: 'CUST-1002',
    customerName: 'Ananya Patel',
    customer_name: 'Ananya Patel',
    customerEmail: 'ananya.patel@example.com',
    customer_email: 'ananya.patel@example.com',
    orderId: 'ORD-GS-9104',
    order_id: 'ORD-GS-9104',
    productId: 'prod-lr-10',
    product_id: 'prod-lr-10',
    productName: 'Wooden Bookcase — 5-Tier',
    product_name: 'Wooden Bookcase — 5-Tier',
    collection: 'Living Room',
    product_category: 'Living Room',
    complaintText: 'I clicked place order once for the 5-tier wooden bookcase, but my banking app shows two identical debits of ₹32,999 from GoodSpace. The second transaction did not generate an order confirmation email. Please reverse the duplicate charge immediately.',
    complaint_text: 'I clicked place order once for the 5-tier wooden bookcase, but my banking app shows two identical debits of ₹32,999 from GoodSpace. The second transaction did not generate an order confirmation email. Please reverse the duplicate charge immediately.',
    category: 'Payment',
    sentiment: 'Negative',
    priority: 'Urgent',
    status: 'Open',
    resolution: '',
    createdTimestamp: '2026-10-15T09:45:00Z',
    created_at: '2026-10-15T09:45:00Z',
    updatedTimestamp: '2026-10-15T09:45:00Z',
    updated_at: '2026-10-15T09:45:00Z',
    assignedTo: 'Unassigned',
    internalNotes: [],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Payment',
      confidenceScore: 0.98,
      sentimentScore: -0.91,
      predictedPriority: 'Urgent',
      extractedEntities: [
        { text: '₹32,999', type: 'CURRENCY' },
        { text: 'Wooden Bookcase', type: 'PRODUCT' },
        { text: 'Living Room', type: 'COLLECTION' },
        { text: 'duplicate debits', type: 'ISSUE_TYPE' }
      ],
      keywords: ['duplicate charge', 'double billing', 'reverse charge', 'payment gateway'],
      similarComplaints: ['CMP-2026-8816'],
      similar_cases: ['CMP-2026-8816'],
      recommendedResolution: 'Inspect payment gateway authorization logs for idempotent key collision; void duplicate pre-auth hold immediately.',
      recommended_resolution: 'Inspect payment gateway authorization logs for idempotent key collision; void duplicate pre-auth hold immediately.',
      rootCauseCluster: 'Payment Gateway Idempotency Retries',
      summary: 'Customer debited twice for ₹32,999 bookcase purchase due to checkout network latency retry.'
    }
  },

  // =========================================================================
  // CASE 4: CMP-2026-8803 - Priya Shah (Kitchen & Dining / Shattered)
  // =========================================================================
  {
    id: 'CMP-2026-8803',
    complaint_id: 'CMP-2026-8803',
    customerId: 'CUST-1004',
    customer_id: 'CUST-1004',
    customerName: 'Priya Shah',
    customer_name: 'Priya Shah',
    customerEmail: 'priya.shah@example.com',
    customer_email: 'priya.shah@example.com',
    orderId: 'ORD-GS-7721',
    order_id: 'ORD-GS-7721',
    productId: 'prod-kd-01',
    product_id: 'prod-kd-01',
    productName: 'Ceramic Dinnerware Set — 16-Piece',
    product_name: 'Ceramic Dinnerware Set — 16-Piece',
    collection: 'Kitchen & Dining',
    product_category: 'Kitchen & Dining',
    complaintText: 'The 16-piece handcrafted ceramic dinnerware set arrived today, but three dinner plates and two soup bowls were shattered into pieces inside the box. There was barely any bubble wrap and no honeycomb dividers inside. Very disappointed as this was a wedding gift.',
    complaint_text: 'The 16-piece handcrafted ceramic dinnerware set arrived today, but three dinner plates and two soup bowls were shattered into pieces inside the box. There was barely any bubble wrap and no honeycomb dividers inside. Very disappointed as this was a wedding gift!',
    category: 'Product Quality',
    sentiment: 'Negative',
    priority: 'High',
    status: 'Escalated',
    resolution: '',
    createdTimestamp: '2026-10-14T14:20:00Z',
    created_at: '2026-10-14T14:20:00Z',
    updatedTimestamp: '2026-10-15T08:00:00Z',
    updated_at: '2026-10-15T08:00:00Z',
    assignedTo: 'Priya Shah (Quality Assurance)',
    internalNotes: [
      {
        id: 'note-8803-1',
        author: 'Priya Shah',
        text: 'Received customer damage photos; inner corrugated divider inserts were missing from the production packing line. Escalated to warehouse pack bench supervisor.',
        timestamp: '2026-10-15T08:00:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.96,
      sentimentScore: -0.88,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Ceramic Dinnerware Set', type: 'PRODUCT' },
        { text: 'Kitchen & Dining', type: 'COLLECTION' },
        { text: 'shattered plates', type: 'DAMAGE' },
        { text: 'wedding gift', type: 'CONTEXT' }
      ],
      keywords: ['shattered plates', 'damaged in transit', 'insufficient bubble wrap', 'wedding gift'],
      similarComplaints: ['CMP00124', 'CMP-2026-8818'],
      similar_cases: ['CMP00124', 'CMP-2026-8818'],
      recommendedResolution: 'Offer priority 1-day replacement with reinforced crating or provide 100% refund plus ₹1,500 apology store voucher.',
      recommended_resolution: 'Offer priority 1-day replacement with reinforced crating or provide 100% refund plus ₹1,500 apology store voucher.',
      rootCauseCluster: 'Fragile Goods Packaging Defect',
      summary: 'Handcrafted ceramic dinnerware arrived shattered due to inadequate inner cushioning; wedding gift urgency.'
    }
  },

  // =========================================================================
  // CASE 5: CMP-2026-8804 - Rohan Mehta (Kitchen & Dining / Refund Lag)
  // =========================================================================
  {
    id: 'CMP-2026-8804',
    complaint_id: 'CMP-2026-8804',
    customerId: 'CUST-1003',
    customer_id: 'CUST-1003',
    customerName: 'Rohan Mehta',
    customer_name: 'Rohan Mehta',
    customerEmail: 'rohan.mehta@example.com',
    customer_email: 'rohan.mehta@example.com',
    orderId: 'ORD-GS-9932',
    order_id: 'ORD-GS-9932',
    productId: 'prod-kd-10',
    product_id: 'prod-kd-10',
    productName: 'Marble Rotating Spice Turntable',
    product_name: 'Marble Rotating Spice Turntable',
    collection: 'Kitchen & Dining',
    product_category: 'Kitchen & Dining',
    complaintText: 'I returned the marble spice turntable ten days ago via the prepaid courier label. Tracking shows delivered to the returns intake warehouse on Monday, but my ₹4,299 refund has not been credited. Can someone confirm when this will be completed?',
    complaint_text: 'I returned the marble spice turntable ten days ago via the prepaid courier label. Tracking shows delivered to the returns intake warehouse on Monday, but my ₹4,299 refund has not been credited. Can someone confirm when this will be completed?',
    category: 'Refund',
    sentiment: 'Neutral',
    priority: 'Medium',
    status: 'Resolved',
    resolution: 'Refund processed manually via payment gateway with ARN ref 449102. Bank settlement notice emailed to customer.',
    createdTimestamp: '2026-10-13T11:05:00Z',
    created_at: '2026-10-13T11:05:00Z',
    updatedTimestamp: '2026-10-14T16:30:00Z',
    updated_at: '2026-10-14T16:30:00Z',
    assignedTo: 'Meera Kulkarni (Account Lead)',
    internalNotes: [
      {
        id: 'note-8804-1',
        author: 'Finance Team',
        text: 'Warehouse intake queue cleared; refund triggered via UPI gateway portal with ARN ref 449102.',
        timestamp: '2026-10-14T16:25:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Refund',
      confidenceScore: 0.92,
      sentimentScore: -0.25,
      predictedPriority: 'Medium',
      extractedEntities: [
        { text: 'ORD-GS-9932', type: 'ORDER_ID' },
        { text: 'Marble Rotating Spice Turntable', type: 'PRODUCT' },
        { text: 'Kitchen & Dining', type: 'COLLECTION' },
        { text: '₹4,299', type: 'CURRENCY' }
      ],
      keywords: ['return delivered', 'refund delay', 'warehouse intake', 'prepaid label'],
      similarComplaints: ['CMP-2026-8817'],
      similar_cases: ['CMP-2026-8817'],
      recommendedResolution: 'Match return barcode in warehouse returns queue and release funds to customer payment account.',
      recommended_resolution: 'Match return barcode in warehouse returns queue and release funds to customer payment account.',
      rootCauseCluster: 'Returns Inspection Queue Backlog',
      summary: 'Customer returned marble turntable 10 days ago, warehouse intake completed Monday but automated webhook did not trigger.'
    }
  },

  // =========================================================================
  // CASE 6: CMP-2026-8806 - Aditya Gupta (Lighting / Support Chat Disconnect)
  // =========================================================================
  {
    id: 'CMP-2026-8806',
    complaint_id: 'CMP-2026-8806',
    customerId: 'CUST-1007',
    customer_id: 'CUST-1007',
    customerName: 'Aditya Gupta',
    customer_name: 'Aditya Gupta',
    customerEmail: 'aditya.gupta@example.com',
    customer_email: 'aditya.gupta@example.com',
    orderId: 'ORD-GS-8419',
    order_id: 'ORD-GS-8419',
    productId: 'prod-lt-04',
    product_id: 'prod-lt-04',
    productName: 'Rattan Pendant Ceiling Light',
    product_name: 'Rattan Pendant Ceiling Light',
    collection: 'Lighting',
    product_category: 'Lighting',
    complaintText: 'Your live chat representative hung up the chat while I was explaining a dimmer wiring compatibility issue on the Rattan Pendant Light. Electricians are arriving tomorrow morning to install our dining lighting. Extremely dismissive treatment after spending over ₹1,20,000 on your store.',
    complaint_text: 'Your live chat representative hung up the chat while I was explaining a dimmer wiring compatibility issue on the Rattan Pendant Light. Electricians are arriving tomorrow morning to install our dining lighting. Extremely dismissive treatment after spending over ₹1,20,000 on your store.',
    category: 'Customer Support',
    sentiment: 'Negative',
    priority: 'High',
    status: 'In Progress',
    resolution: '',
    createdTimestamp: '2026-10-14T18:40:00Z',
    created_at: '2026-10-14T18:40:00Z',
    updatedTimestamp: '2026-10-15T09:00:00Z',
    updated_at: '2026-10-15T09:00:00Z',
    assignedTo: 'Rajesh Sharma (Operations Supervisor)',
    internalNotes: [
      {
        id: 'note-8806-1',
        author: 'Rajesh Sharma',
        text: 'Pulled chat session logs #CH-9921; agent network dropped abruptly without reconnect prompt. Contacted customer directly via VIP hotline with electrical specs.',
        timestamp: '2026-10-15T09:00:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Customer Support',
      confidenceScore: 0.93,
      sentimentScore: -0.85,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Rattan Pendant Ceiling Light', type: 'PRODUCT' },
        { text: 'Lighting', type: 'COLLECTION' },
        { text: 'live chat', type: 'CHANNEL' },
        { text: 'VIP customer', type: 'TIER' }
      ],
      keywords: ['chat disconnected', 'dismissive treatment', 'VIP customer', 'wiring issue'],
      similarComplaints: ['CMP-2026-8808'],
      similar_cases: ['CMP-2026-8808'],
      recommendedResolution: 'Personal phone outreach by support lead; direct technical wiring diagram emailed and complimentary compatible dimmer switch offered.',
      recommended_resolution: 'Personal phone outreach by support lead; direct technical wiring diagram emailed and complimentary compatible dimmer switch offered.',
      rootCauseCluster: 'Chat Agent Disconnect / Session Drop',
      summary: 'VIP customer experienced abrupt chat disconnect while discussing ceiling pendant dimmer wiring; urgent electrician install.'
    }
  },

  // =========================================================================
  // CASE 7: CMP-2026-8807 - Arjun Verma (Living Room / Color Desync)
  // =========================================================================
  {
    id: 'CMP-2026-8807',
    complaint_id: 'CMP-2026-8807',
    customerId: 'CUST-1005',
    customer_id: 'CUST-1005',
    customerName: 'Arjun Verma',
    customer_name: 'Arjun Verma',
    customerEmail: 'arjun.verma@example.com',
    customer_email: 'arjun.verma@example.com',
    orderId: 'ORD-GS-6612',
    order_id: 'ORD-GS-6612',
    productId: 'prod-lr-04',
    product_id: 'prod-lr-04',
    productName: 'Ceramic Flower Vase — Terracotta',
    product_name: 'Ceramic Flower Vase — Terracotta',
    collection: 'Living Room',
    product_category: 'Living Room',
    complaintText: 'The color of the terracotta flower vase is significantly lighter and more salmon-pink in real life than pictured on your website catalog. It does not match my walnut living room decor as intended.',
    complaint_text: 'The color of the terracotta flower vase is significantly lighter and more salmon-pink in real life than pictured on your website catalog. It does not match my walnut living room decor as intended.',
    category: 'Product Quality',
    sentiment: 'Neutral',
    priority: 'Low',
    status: 'Closed',
    resolution: 'Customer provided with prepaid return label and accepted a ₹1,000 exchange credit towards darker glazed planter.',
    createdTimestamp: '2026-10-12T15:20:00Z',
    created_at: '2026-10-12T15:20:00Z',
    updatedTimestamp: '2026-10-13T14:10:00Z',
    updated_at: '2026-10-13T14:10:00Z',
    assignedTo: 'Rahul Nair',
    internalNotes: [
      {
        id: 'note-8807-1',
        author: 'Rahul Nair',
        text: 'Verified studio photography white-balance; catalog image updated on CMS to better reflect natural clay variation.',
        timestamp: '2026-10-13T14:00:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.89,
      sentimentScore: -0.2,
      predictedPriority: 'Low',
      extractedEntities: [
        { text: 'Ceramic Flower Vase', type: 'PRODUCT' },
        { text: 'Living Room', type: 'COLLECTION' },
        { text: 'color mismatch', type: 'ISSUE' }
      ],
      keywords: ['color difference', 'catalog photo discrepancy', 'exchange requested'],
      similarComplaints: ['CMP-2026-8819'],
      similar_cases: ['CMP-2026-8819'],
      recommendedResolution: 'Standard exchange or store credit; report color calibration to merchandising photography team.',
      recommended_resolution: 'Standard exchange or store credit; report color calibration to merchandising photography team.',
      rootCauseCluster: 'Product Image Color Calibration',
      summary: 'Vase color lighter than web studio photos; customer satisfied with exchange credit.'
    }
  },

  // =========================================================================
  // CASE 8: CMP-2026-8808 - Neha Joshi (Lighting / False Delivery Scan)
  // =========================================================================
  {
    id: 'CMP-2026-8808',
    complaint_id: 'CMP-2026-8808',
    customerId: 'CUST-1008',
    customer_id: 'CUST-1008',
    customerName: 'Neha Joshi',
    customer_name: 'Neha Joshi',
    customerEmail: 'neha.joshi@example.com',
    customer_email: 'neha.joshi@example.com',
    orderId: 'ORD-GS-8840',
    order_id: 'ORD-GS-8840',
    productId: 'prod-lt-02',
    product_id: 'prod-lt-02',
    productName: 'Brass Arc Floor Lamp',
    product_name: 'Brass Arc Floor Lamp',
    collection: 'Lighting',
    product_category: 'Lighting',
    complaintText: 'I received an email stating my Brass Arc Floor Lamp was delivered to my front porch, but security cameras confirm no delivery vehicle arrived at 2:15 PM. Package was likely misdelivered to an adjacent address.',
    complaint_text: 'I received an email stating my Brass Arc Floor Lamp was delivered to my front porch, but security cameras confirm no delivery vehicle arrived at 2:15 PM. Package was likely misdelivered to an adjacent address.',
    category: 'Delivery',
    sentiment: 'Negative',
    priority: 'High',
    status: 'Resolved',
    resolution: 'Courier contacted; driver misdelivered to #42 Oak St instead of #42 Elm St. Driver retrieved and delivered parcel safely by 4:30 PM.',
    createdTimestamp: '2026-10-14T12:00:00Z',
    created_at: '2026-10-14T12:00:00Z',
    updatedTimestamp: '2026-10-14T15:30:00Z',
    updated_at: '2026-10-14T15:30:00Z',
    assignedTo: 'Ananya Mehta',
    internalNotes: [
      {
        id: 'note-8808-1',
        author: 'Ananya Mehta',
        text: 'Dispatched courier field check; driver rectified delivery directly.',
        timestamp: '2026-10-14T15:15:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Delivery',
      confidenceScore: 0.94,
      sentimentScore: -0.65,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Brass Arc Floor Lamp', type: 'PRODUCT' },
        { text: 'Lighting', type: 'COLLECTION' },
        { text: 'security camera', type: 'EVIDENCE' },
        { text: 'adjacent address', type: 'SUSPECTED_LOCATION' }
      ],
      keywords: ['false delivery scan', 'missing package', 'misdelivered street', 'camera evidence'],
      similarComplaints: ['CMP-2026-8801'],
      similar_cases: ['CMP-2026-8801'],
      recommendedResolution: 'Contact courier dispatch with driver GPS pinpoint and initiate immediate neighborhood sweep.',
      recommended_resolution: 'Contact courier dispatch with driver GPS pinpoint and initiate immediate neighborhood sweep.',
      rootCauseCluster: 'Last-Mile Driver GPS Misdirection',
      summary: 'Delivery scan marked completed but not delivered; driver delivered floor lamp to duplicate street number on adjacent lane.'
    }
  },

  // =========================================================================
  // CASE 9: CMP-2026-8811 - Priya Sharma (Workspace / Chair Mechanism)
  // =========================================================================
  {
    id: 'CMP-2026-8811',
    complaint_id: 'CMP-2026-8811',
    customerId: 'CUST-8821',
    customer_id: 'CUST-8821',
    customerName: 'Priya Sharma',
    customer_name: 'Priya Sharma',
    customerEmail: 'user@goodspace.eco',
    customer_email: 'user@goodspace.eco',
    orderId: 'ORD-GS-9904',
    order_id: 'ORD-GS-9904',
    productId: 'prod-ws-01',
    product_id: 'prod-ws-01',
    productName: 'Mesh Ergonomic Office Chair — Black',
    product_name: 'Mesh Ergonomic Office Chair — Black',
    collection: 'Workspace',
    product_category: 'Workspace',
    complaintText: 'The synchronous recline tilt-lock lever on the mesh ergonomic office chair slips under body weight and will not stay locked in upright working posture. It causes severe lower back strain after 30 minutes.',
    complaint_text: 'The synchronous recline tilt-lock lever on the mesh ergonomic office chair slips under body weight and will not stay locked in upright working posture. It causes severe lower back strain after 30 minutes.',
    category: 'Product Quality',
    sentiment: 'Negative',
    priority: 'High',
    status: 'In Progress',
    resolution: '',
    createdTimestamp: '2026-10-15T11:20:00Z',
    created_at: '2026-10-15T11:20:00Z',
    updatedTimestamp: '2026-10-15T12:00:00Z',
    updated_at: '2026-10-15T12:00:00Z',
    assignedTo: 'Ananya Mehta',
    internalNotes: [
      {
        id: 'note-8811-1',
        author: 'Ananya Mehta',
        text: 'Confirmed batch WS-01-B4 has loose tension pin on tilt mechanism. Dispatched replacement mechanism assembly under warranty.',
        timestamp: '2026-10-15T12:00:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.95,
      sentimentScore: -0.78,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Mesh Ergonomic Office Chair', type: 'PRODUCT' },
        { text: 'Workspace', type: 'COLLECTION' },
        { text: 'tilt-lock lever slips', type: 'MECHANISM_DEFECT' },
        { text: 'back strain', type: 'IMPACT' }
      ],
      keywords: ['defective chair mechanism', 'tilt lock slipping', 'workspace ergonomics', 'replacement part'],
      similarComplaints: ['CMP00124', 'CMP-2026-8812'],
      similar_cases: ['CMP00124', 'CMP-2026-8812'],
      recommendedResolution: 'Dispatch replacement heavy-duty tilt mechanism assembly with video installation guide or offer complete chair replacement.',
      recommended_resolution: 'Dispatch replacement heavy-duty tilt mechanism assembly with video installation guide or offer complete chair replacement.',
      rootCauseCluster: 'Workspace Chair Tilt Pin Batch Defect',
      summary: 'Mesh ergonomic chair tilt-lock fails to anchor upright under normal load; customer experiences ergonomic back strain.'
    }
  },

  // =========================================================================
  // CASE 10: CMP-2026-8812 - Ananya Patel (Living Room / Scratched Table)
  // =========================================================================
  {
    id: 'CMP-2026-8812',
    complaint_id: 'CMP-2026-8812',
    customerId: 'CUST-1002',
    customer_id: 'CUST-1002',
    customerName: 'Ananya Patel',
    customer_name: 'Ananya Patel',
    customerEmail: 'ananya.patel@example.com',
    customer_email: 'ananya.patel@example.com',
    orderId: 'ORD-GS-9150',
    order_id: 'ORD-GS-9150',
    productId: 'prod-lr-03',
    product_id: 'prod-lr-03',
    productName: 'Travertine Coffee Table — Beige',
    product_name: 'Travertine Coffee Table — Beige',
    collection: 'Living Room',
    product_category: 'Living Room',
    complaintText: 'Upon uncrating the Travertine Coffee Table, we found two 4-inch gouges across the honed marble top surface. For a ₹21,999 designer table, delivering scratched stone is unacceptable.',
    complaint_text: 'Upon uncrating the Travertine Coffee Table, we found two 4-inch gouges across the honed marble top surface. For a ₹21,999 designer table, delivering scratched stone is unacceptable.',
    category: 'Product Quality',
    sentiment: 'Negative',
    priority: 'Medium',
    status: 'Open',
    resolution: '',
    createdTimestamp: '2026-10-15T07:45:00Z',
    created_at: '2026-10-15T07:45:00Z',
    updatedTimestamp: '2026-10-15T07:45:00Z',
    updated_at: '2026-10-15T07:45:00Z',
    assignedTo: 'Unassigned',
    internalNotes: [],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.92,
      sentimentScore: -0.74,
      predictedPriority: 'Medium',
      extractedEntities: [
        { text: 'Travertine Coffee Table', type: 'PRODUCT' },
        { text: 'Living Room', type: 'COLLECTION' },
        { text: 'honed marble', type: 'MATERIAL' },
        { text: 'gouges across surface', type: 'DAMAGE' }
      ],
      keywords: ['scratched table', 'marble damage', 'living room furniture', 'designer stone'],
      similarComplaints: ['CMP00124', 'CMP-2026-8803'],
      similar_cases: ['CMP00124', 'CMP-2026-8803'],
      recommendedResolution: 'Offer professional on-site stone polishing or arrange complimentary exchange with reinforced protective plywood crate.',
      recommended_resolution: 'Offer professional on-site stone polishing or arrange complimentary exchange with reinforced protective plywood crate.',
      rootCauseCluster: 'Natural Stone In-Transit Strapping Friction',
      summary: 'Travertine coffee table delivered with surface scratches across honed top; customer seeking replacement or refinish.'
    }
  },

  // =========================================================================
  // CASE 11: CMP-2026-8813 - Aarav Sharma (Aromatherapy / Diffuser Component)
  // =========================================================================
  {
    id: 'CMP-2026-8813',
    complaint_id: 'CMP-2026-8813',
    customerId: 'CUST-1001',
    customer_id: 'CUST-1001',
    customerName: 'Aarav Sharma',
    customer_name: 'Aarav Sharma',
    customerEmail: 'aarav.sharma@example.com',
    customer_email: 'aarav.sharma@example.com',
    orderId: 'ORD-GS-8831',
    order_id: 'ORD-GS-8831',
    productId: 'prod-at-01',
    product_id: 'prod-at-01',
    productName: 'Ceramic Essential Oil Diffuser — White',
    product_name: 'Ceramic Essential Oil Diffuser — White',
    collection: 'Aromatherapy',
    product_category: 'Aromatherapy',
    complaintText: 'The ultrasonic mist plate on the ceramic essential oil diffuser stopped producing mist on day 4. The reservoir retains water, but the ceramic transducer makes an audible high-frequency buzz.',
    complaint_text: 'The ultrasonic mist plate on the ceramic essential oil diffuser stopped producing mist on day 4. The reservoir retains water, but the ceramic transducer makes an audible high-frequency buzz.',
    category: 'Product Quality',
    sentiment: 'Negative',
    priority: 'Medium',
    status: 'Resolved',
    resolution: 'New replacement ultrasonic internal base unit dispatched under warranty. Customer retained decorative outer porcelain cover.',
    createdTimestamp: '2026-10-11T14:10:00Z',
    created_at: '2026-10-11T14:10:00Z',
    updatedTimestamp: '2026-10-12T16:00:00Z',
    updated_at: '2026-10-12T16:00:00Z',
    assignedTo: 'Rahul Nair',
    internalNotes: [
      {
        id: 'note-8813-1',
        author: 'Rahul Nair',
        text: 'Transducer plate seal failure identified in batch AT-01-9. Supplier notified.',
        timestamp: '2026-10-12T15:45:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.94,
      sentimentScore: -0.62,
      predictedPriority: 'Medium',
      extractedEntities: [
        { text: 'Ceramic Essential Oil Diffuser', type: 'PRODUCT' },
        { text: 'Aromatherapy', type: 'COLLECTION' },
        { text: 'ultrasonic mist plate', type: 'COMPONENT' },
        { text: 'buzzing noise', type: 'SYMPTOM' }
      ],
      keywords: ['diffuser broken', 'no mist', 'ultrasonic transducer', 'aromatherapy defect'],
      similarComplaints: ['CMP00124', 'CMP-2026-8815'],
      similar_cases: ['CMP00124', 'CMP-2026-8815'],
      recommendedResolution: 'Dispatch replacement motorized base unit immediately; advise customer to clean sensor with isopropyl alcohol.',
      recommended_resolution: 'Dispatch replacement motorized base unit immediately; advise customer to clean sensor with isopropyl alcohol.',
      rootCauseCluster: 'Ultrasonic Transducer Seal Failure',
      summary: 'Ceramic diffuser ultrasonic plate failed after 4 days of use; buzzing noise without mist generation.'
    }
  },

  // =========================================================================
  // CASE 12: CMP-2026-8814 - Rohan Mehta (Kitchen & Dining / Missing Cutlery)
  // =========================================================================
  {
    id: 'CMP-2026-8814',
    complaint_id: 'CMP-2026-8814',
    customerId: 'CUST-1003',
    customer_id: 'CUST-1003',
    customerName: 'Rohan Mehta',
    customer_name: 'Rohan Mehta',
    customerEmail: 'rohan.mehta@example.com',
    customer_email: 'rohan.mehta@example.com',
    orderId: 'ORD-GS-8201',
    order_id: 'ORD-GS-8201',
    productId: 'prod-kd-03',
    product_id: 'prod-kd-03',
    productName: 'Stainless Steel Cutlery Set — Gold',
    product_name: 'Stainless Steel Cutlery Set — Gold',
    collection: 'Kitchen & Dining',
    product_category: 'Kitchen & Dining',
    complaintText: 'Our gold stainless steel cutlery set arrived today, but the dessert spoon 4-pack tray insert was completely empty inside the gift presentation box. All other pieces were present.',
    complaint_text: 'Our gold stainless steel cutlery set arrived today, but the dessert spoon 4-pack tray insert was completely empty inside the gift presentation box. All other pieces were present.',
    category: 'Delivery',
    sentiment: 'Neutral',
    priority: 'Medium',
    status: 'Closed',
    resolution: 'Dispatched missing dessert spoon 4-pack via courier with complimentary velvet storage pouch and ₹500 courtesy credit.',
    createdTimestamp: '2026-10-10T12:00:00Z',
    created_at: '2026-10-10T12:00:00Z',
    updatedTimestamp: '2026-10-11T14:30:00Z',
    updated_at: '2026-10-11T14:30:00Z',
    assignedTo: 'Rahul Nair',
    internalNotes: [
      {
        id: 'note-8814-1',
        author: 'Rahul Nair',
        text: 'Factory boxing QA missed single compartment fill. Sent replacement parcel.',
        timestamp: '2026-10-11T14:00:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Delivery',
      confidenceScore: 0.91,
      sentimentScore: -0.32,
      predictedPriority: 'Medium',
      extractedEntities: [
        { text: 'Stainless Steel Cutlery Set', type: 'PRODUCT' },
        { text: 'Kitchen & Dining', type: 'COLLECTION' },
        { text: 'dessert spoon 4-pack', type: 'MISSING_ITEM' }
      ],
      keywords: ['missing item', 'incomplete cutlery set', 'kitchenware pack omission'],
      similarComplaints: ['CMP-2026-8820'],
      similar_cases: ['CMP-2026-8820'],
      recommendedResolution: 'Dispatch missing pieces immediately via expedited courier with small store credit apology.',
      recommended_resolution: 'Dispatch missing pieces immediately via expedited courier with small store credit apology.',
      rootCauseCluster: 'Packaging Bench Piece Omission',
      summary: 'Gold cutlery set delivered with missing 4-pack dessert spoon tray; customer requests fulfillment.'
    }
  },

  // =========================================================================
  // CASE 13: CMP-2026-8815 - Kavya Desai (Aromatherapy / Packaging Puncture)
  // =========================================================================
  {
    id: 'CMP-2026-8815',
    complaint_id: 'CMP-2026-8815',
    customerId: 'CUST-1006',
    customer_id: 'CUST-1006',
    customerName: 'Kavya Desai',
    customer_name: 'Kavya Desai',
    customerEmail: 'kavya.desai@example.com',
    customer_email: 'kavya.desai@example.com',
    orderId: 'ORD-GS-7740',
    order_id: 'ORD-GS-7740',
    productId: 'prod-at-03',
    product_id: 'prod-at-03',
    productName: 'Scented Soy Candle in Concrete Jar',
    product_name: 'Scented Soy Candle in Concrete Jar',
    collection: 'Aromatherapy',
    product_category: 'Aromatherapy',
    complaintText: 'The shipping carton arrived heavily punctured on one side. While the concrete jar stayed intact, the hot transit melted wax across the decorative gift box and stained the cotton dust bag.',
    complaint_text: 'The shipping carton arrived heavily punctured on one side. While the concrete jar stayed intact, the hot transit melted wax across the decorative gift box and stained the cotton dust bag.',
    category: 'Product Quality',
    sentiment: 'Negative',
    priority: 'Medium',
    status: 'Open',
    resolution: '',
    createdTimestamp: '2026-10-15T08:15:00Z',
    created_at: '2026-10-15T08:15:00Z',
    updatedTimestamp: '2026-10-15T08:15:00Z',
    updated_at: '2026-10-15T08:15:00Z',
    assignedTo: 'Unassigned',
    internalNotes: [],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.93,
      sentimentScore: -0.68,
      predictedPriority: 'Medium',
      extractedEntities: [
        { text: 'Scented Soy Candle', type: 'PRODUCT' },
        { text: 'Aromatherapy', type: 'COLLECTION' },
        { text: 'punctured carton', type: 'CARRIER_DAMAGE' },
        { text: 'melted wax', type: 'THERMAL_DEFECT' }
      ],
      keywords: ['damaged packaging', 'melted wax', 'punctured box', 'candle defect'],
      similarComplaints: ['CMP00124', 'CMP-2026-8803'],
      similar_cases: ['CMP00124', 'CMP-2026-8803'],
      recommendedResolution: 'Issue complimentary replacement candle with insulated bubble sleeve and file carrier damage claim.',
      recommended_resolution: 'Issue complimentary replacement candle with insulated bubble sleeve and file carrier damage claim.',
      rootCauseCluster: 'Carrier Carton Puncture & Thermal Exposure',
      summary: 'Concrete candle jar survived carton puncture but melted wax damaged presentation packaging.'
    }
  },

  // =========================================================================
  // CASE 14: CMP-2026-8816 - Vivaan Malhotra (Workspace / Payment Webhook Lag)
  // =========================================================================
  {
    id: 'CMP-2026-8816',
    complaint_id: 'CMP-2026-8816',
    customerId: 'CUST-1011',
    customer_id: 'CUST-1011',
    customerName: 'Vivaan Malhotra',
    customer_name: 'Vivaan Malhotra',
    customerEmail: 'vivaan.malhotra@example.com',
    customer_email: 'vivaan.malhotra@example.com',
    orderId: 'ORD-GS-9912',
    order_id: 'ORD-GS-9912',
    productId: 'prod-ws-02',
    product_id: 'prod-ws-02',
    productName: 'Walnut Monitor Stand Riser',
    product_name: 'Walnut Monitor Stand Riser',
    collection: 'Workspace',
    product_category: 'Workspace',
    complaintText: 'My bank debited ₹5,499 for the Walnut Monitor Stand via UPI, but your website displayed an internal server error during order creation. The amount has left my account but no order shows in my account dashboard.',
    complaint_text: 'My bank debited ₹5,499 for the Walnut Monitor Stand via UPI, but your website displayed an internal server error during order creation. The amount has left my account but no order shows in my account dashboard.',
    category: 'Payment',
    sentiment: 'Negative',
    priority: 'High',
    status: 'Open',
    resolution: '',
    createdTimestamp: '2026-10-15T06:50:00Z',
    created_at: '2026-10-15T06:50:00Z',
    updatedTimestamp: '2026-10-15T06:50:00Z',
    updated_at: '2026-10-15T06:50:00Z',
    assignedTo: 'Unassigned',
    internalNotes: [],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Payment',
      confidenceScore: 0.97,
      sentimentScore: -0.84,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Walnut Monitor Stand', type: 'PRODUCT' },
        { text: 'Workspace', type: 'COLLECTION' },
        { text: '₹5,499', type: 'CURRENCY' },
        { text: 'UPI debit', type: 'METHOD' }
      ],
      keywords: ['payment deducted', 'order not created', 'UPI timeout', 'missing confirmation'],
      similarComplaints: ['CMP-2026-8802'],
      similar_cases: ['CMP-2026-8802'],
      recommendedResolution: 'Cross-reference gateway transaction ID; manually generate and link order ORD-GS-9912 or initiate instant bank reversal.',
      recommended_resolution: 'Cross-reference gateway transaction ID; manually generate and link order ORD-GS-9912 or initiate instant bank reversal.',
      rootCauseCluster: 'Payment Gateway Webhook Timeout',
      summary: 'UPI payment deducted for monitor stand but checkout API timeout prevented order generation in CMS.'
    }
  },

  // =========================================================================
  // CASE 15: CMP-2026-8817 - Aditi Kapoor (Living Room / Return Pickup Missed)
  // =========================================================================
  {
    id: 'CMP-2026-8817',
    complaint_id: 'CMP-2026-8817',
    customerId: 'CUST-1012',
    customer_id: 'CUST-1012',
    customerName: 'Aditi Kapoor',
    customer_name: 'Aditi Kapoor',
    customerEmail: 'aditi.kapoor@example.com',
    customer_email: 'aditi.kapoor@example.com',
    orderId: 'ORD-GS-9502',
    order_id: 'ORD-GS-9502',
    productId: 'prod-lr-02',
    product_id: 'prod-lr-02',
    productName: 'Wool Area Rug — Grey',
    product_name: 'Wool Area Rug — Grey',
    collection: 'Living Room',
    product_category: 'Living Room',
    complaintText: 'I booked a bulky freight return pickup for the 8x10 wool area rug for Tuesday between 10am-2pm. No courier arrived. The rescheduled Thursday slot was also missed without any notification. The rolled rug is blocking our hallway.',
    complaint_text: 'I booked a bulky freight return pickup for the 8x10 wool area rug for Tuesday between 10am-2pm. No courier arrived. The rescheduled Thursday slot was also missed without any notification. The rolled rug is blocking our hallway.',
    category: 'Refund',
    sentiment: 'Negative',
    priority: 'Medium',
    status: 'In Progress',
    resolution: '',
    createdTimestamp: '2026-10-14T16:00:00Z',
    created_at: '2026-10-14T16:00:00Z',
    updatedTimestamp: '2026-10-15T09:30:00Z',
    updated_at: '2026-10-15T09:30:00Z',
    assignedTo: 'Rahul Nair',
    internalNotes: [
      {
        id: 'note-8817-1',
        author: 'Rahul Nair',
        text: 'Carrier hub missed bulky route; escalated directly to Regional 3PL supervisor for guaranteed Saturday 9AM truck pickup.',
        timestamp: '2026-10-15T09:30:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Refund',
      confidenceScore: 0.91,
      sentimentScore: -0.72,
      predictedPriority: 'Medium',
      extractedEntities: [
        { text: 'Wool Area Rug', type: 'PRODUCT' },
        { text: 'Living Room', type: 'COLLECTION' },
        { text: 'bulky freight pickup', type: 'SERVICE' },
        { text: 'missed two slots', type: 'INCIDENT' }
      ],
      keywords: ['missed return pickup', 'bulky rug return', 'courier no show', 'blocked hallway'],
      similarComplaints: ['CMP-2026-8804', 'CMP-2026-8801'],
      similar_cases: ['CMP-2026-8804', 'CMP-2026-8801'],
      recommendedResolution: 'Schedule dedicated priority freight courier window and credit ₹1,000 goodwill voucher for customer inconvenience.',
      recommended_resolution: 'Schedule dedicated priority freight courier window and credit ₹1,000 goodwill voucher for customer inconvenience.',
      rootCauseCluster: '3PL Bulky Goods Reverse Logistics Miss',
      summary: 'Bulky wool rug return pickup missed twice by 3PL logistics partner; rug obstructing customer residence.'
    }
  },

  // =========================================================================
  // CASE 16: CMP-2026-8818 - Rahul Nair (Lighting / Replacement Lamp)
  // =========================================================================
  {
    id: 'CMP-2026-8818',
    complaint_id: 'CMP-2026-8818',
    customerId: 'CUST-1013',
    customer_id: 'CUST-1013',
    customerName: 'Rahul Nair',
    customer_name: 'Rahul Nair',
    customerEmail: 'rahul.nair@example.com',
    customer_email: 'rahul.nair@example.com',
    orderId: 'ORD-GS-8914',
    order_id: 'ORD-GS-8914',
    productId: 'prod-lt-07',
    product_id: 'prod-lt-07',
    productName: 'Glass Bedside Table Lamp',
    product_name: 'Glass Bedside Table Lamp',
    collection: 'Lighting',
    product_category: 'Lighting',
    complaintText: 'The smoked glass dome on the bedside table lamp sustained a crack across the rim during transit. I sent photos 3 days ago requesting a replacement dome under warranty, but haven’t received a tracking update.',
    complaint_text: 'The smoked glass dome on the bedside table lamp sustained a crack across the rim during transit. I sent photos 3 days ago requesting a replacement dome under warranty, but haven’t received a tracking update.',
    category: 'Product Quality',
    sentiment: 'Neutral',
    priority: 'High',
    status: 'In Progress',
    resolution: '',
    createdTimestamp: '2026-10-13T10:15:00Z',
    created_at: '2026-10-13T10:15:00Z',
    updatedTimestamp: '2026-10-14T11:00:00Z',
    updated_at: '2026-10-14T11:00:00Z',
    assignedTo: 'Priya Shah (QA)',
    internalNotes: [
      {
        id: 'note-8818-1',
        author: 'Priya Shah',
        text: 'Damage verified via photo upload. Approved zero-cost replacement dispatch without requiring hazardous broken glass return.',
        timestamp: '2026-10-14T11:00:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.95,
      sentimentScore: -0.45,
      predictedPriority: 'High',
      extractedEntities: [
        { text: 'Glass Bedside Table Lamp', type: 'PRODUCT' },
        { text: 'Lighting', type: 'COLLECTION' },
        { text: 'cracked rim', type: 'DAMAGE' },
        { text: 'smoked glass', type: 'MATERIAL' }
      ],
      keywords: ['cracked glass lamp', 'replacement requested', 'lighting damage', 'transit crack'],
      similarComplaints: ['CMP00124', 'CMP-2026-8803'],
      similar_cases: ['CMP00124', 'CMP-2026-8803'],
      recommendedResolution: 'Confirm replacement eligibility, authorize zero-cost courier dispatch for replacement glass shade, and close case upon delivery.',
      recommended_resolution: 'Confirm replacement eligibility, authorize zero-cost courier dispatch for replacement glass shade, and close case upon delivery.',
      rootCauseCluster: 'Blown Glass Rim Fragility in Shipping',
      summary: 'Bedside lamp smoked glass dome cracked during delivery; customer provided photos awaiting replacement dispatch.'
    }
  },

  // =========================================================================
  // CASE 17: CMP-2026-8819 - Meera Kulkarni (Workspace / Dimension Discrepancy)
  // =========================================================================
  {
    id: 'CMP-2026-8819',
    complaint_id: 'CMP-2026-8819',
    customerId: 'CUST-1014',
    customer_id: 'CUST-1014',
    customerName: 'Meera Kulkarni',
    customer_name: 'Meera Kulkarni',
    customerEmail: 'meera.kulkarni@example.com',
    customer_email: 'meera.kulkarni@example.com',
    orderId: 'ORD-GS-7619',
    order_id: 'ORD-GS-7619',
    productId: 'prod-ws-10',
    product_id: 'prod-ws-10',
    productName: 'Steel Document Letter Tray',
    product_name: 'Steel Document Letter Tray',
    collection: 'Workspace',
    product_category: 'Workspace',
    complaintText: 'The actual width of the steel document letter tray is 34cm, but your website specifications listed 31cm. Because of this 3cm discrepancy, it does not fit into our standard desk organizer drawer. Customer service was polite and processed an exchange for a leather desk mat.',
    complaint_text: 'The actual width of the steel document letter tray is 34cm, but your website specifications listed 31cm. Because of this 3cm discrepancy, it does not fit into our standard desk organizer drawer. Customer service was polite and processed an exchange for a leather desk mat.',
    category: 'Other',
    sentiment: 'Positive',
    priority: 'Low',
    status: 'Closed',
    resolution: 'Website CMS dimension specs updated; customer received full exchange credit towards Leather Desk Mat.',
    createdTimestamp: '2026-10-10T09:30:00Z',
    created_at: '2026-10-10T09:30:00Z',
    updatedTimestamp: '2026-10-11T12:00:00Z',
    updated_at: '2026-10-11T12:00:00Z',
    assignedTo: 'Rahul Nair',
    internalNotes: [
      {
        id: 'note-8819-1',
        author: 'Rahul Nair',
        text: 'Checked physical warehouse sample; dimensions are indeed 34cm. Catalog technical specs amended.',
        timestamp: '2026-10-11T11:45:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Other',
      confidenceScore: 0.88,
      sentimentScore: 0.42,
      predictedPriority: 'Low',
      extractedEntities: [
        { text: 'Steel Document Letter Tray', type: 'PRODUCT' },
        { text: 'Workspace', type: 'COLLECTION' },
        { text: '34cm vs 31cm', type: 'SPEC_ERROR' }
      ],
      keywords: ['dimension discrepancy', 'drawer fit', 'specification error', 'exchange successful'],
      similarComplaints: ['CMP-2026-8807'],
      similar_cases: ['CMP-2026-8807'],
      recommendedResolution: 'Offer free product swap and alert merchandising team to rectify product dimension data.',
      recommended_resolution: 'Offer free product swap and alert merchandising team to rectify product dimension data.',
      rootCauseCluster: 'Product Catalog Dimension Spec Error',
      summary: 'Letter tray 3cm wider than published specifications; customer smoothly exchanged item for desk mat.'
    }
  },

  // =========================================================================
  // CASE 18: CMP-2026-8820 - Karan Shah (Living Room / Missing Hardware)
  // =========================================================================
  {
    id: 'CMP-2026-8820',
    complaint_id: 'CMP-2026-8820',
    customerId: 'CUST-1015',
    customer_id: 'CUST-1015',
    customerName: 'Karan Shah',
    customer_name: 'Karan Shah',
    customerEmail: 'karan.shah@example.com',
    customer_email: 'karan.shah@example.com',
    orderId: 'ORD-GS-8114',
    order_id: 'ORD-GS-8114',
    productId: 'prod-lr-06',
    product_id: 'prod-lr-06',
    productName: 'Oak Floating Wall Shelf',
    product_name: 'Oak Floating Wall Shelf',
    collection: 'Living Room',
    product_category: 'Living Room',
    complaintText: 'The oak floating shelf package arrived without the heavy-duty wall anchors and drilling stencil mentioned on the product manual. Support agent Carlos promptly emailed the digital template PDF and couriered anchors within 24 hours. Excellent support recovery!',
    complaint_text: 'The oak floating shelf package arrived without the heavy-duty wall anchors and drilling stencil mentioned on the product manual. Support agent Carlos promptly emailed the digital template PDF and couriered anchors within 24 hours. Excellent support recovery!',
    category: 'Product Quality',
    sentiment: 'Positive',
    priority: 'Low',
    status: 'Closed',
    resolution: 'Replacement hardware kit and digital template PDF delivered; customer confirmed successful wall installation.',
    createdTimestamp: '2026-10-09T14:00:00Z',
    created_at: '2026-10-09T14:00:00Z',
    updatedTimestamp: '2026-10-10T16:00:00Z',
    updated_at: '2026-10-10T16:00:00Z',
    assignedTo: 'Rahul Nair',
    internalNotes: [
      {
        id: 'note-8820-1',
        author: 'Rahul Nair',
        text: 'PDF template sent via email; express hardware envelope delivered following morning.',
        timestamp: '2026-10-10T15:30:00Z'
      }
    ],
    aiTriage: {
      isSimulated: true,
      suggestedCategory: 'Product Quality',
      confidenceScore: 0.89,
      sentimentScore: 0.65,
      predictedPriority: 'Low',
      extractedEntities: [
        { text: 'Oak Floating Wall Shelf', type: 'PRODUCT' },
        { text: 'Living Room', type: 'COLLECTION' },
        { text: 'wall anchors', type: 'HARDWARE' },
        { text: 'drilling stencil', type: 'ACCESSORY' }
      ],
      keywords: ['missing wall anchors', 'drilling stencil', 'quick resolution', 'positive recovery'],
      similarComplaints: ['CMP-2026-8814'],
      similar_cases: ['CMP-2026-8814'],
      recommendedResolution: 'Email assembly PDF immediately and ship hardware package via priority mail.',
      recommended_resolution: 'Email assembly PDF immediately and ship hardware package via priority mail.',
      rootCauseCluster: 'Packaging Bench Hardware Pack Omission',
      summary: 'Oak floating shelf lacked mounting anchors; immediate support intervention resolved installation issue.'
    }
  }
];
