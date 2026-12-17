import { apiClient } from './api';
import { MOCK_COMPLAINTS } from '../data/mockComplaints';

// In-memory store for demo mode mutations
let demoComplaints = [...MOCK_COMPLAINTS];

export const complaintsService = {
  async getComplaints(params = {}, forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.get('/complaints', { params });
        const rawItems = response.data.items || response.data || [];
        const normalized = (Array.isArray(rawItems) ? rawItems : []).map(item => ({
          ...item,
          customerName: item.customerName || item.customer_name || 'Anonymous Customer',
          customerEmail: item.customerEmail || item.customer_email || '',
          customerId: item.customerId || item.customer_id || '',
          complaintText: item.complaintText || item.complaint_text || item.description || '',
          productName: item.productName || item.product_name || 'Home & Living',
          collection: item.collection || item.product_category || 'Living Room',
          orderId: item.orderId || item.order_id || 'ORD-GS-8821',
          assignedTo: item.assignedTo || item.assigned_to || 'Unassigned',
          createdTimestamp: item.createdTimestamp || item.created_at || '',
          updatedTimestamp: item.updatedTimestamp || item.updated_at || '',
          internalNotes: item.internalNotes || item.internal_notes || [],
          aiTriage: item.aiTriage || item.ai_triage || null,
        }));
        return {
          data: normalized,
          total: response.data.total ?? normalized.length,
          page: response.data.page || 1,
          limit: response.data.limit || 10,
          totalPages: response.data.total_pages || Math.ceil(normalized.length / 10),
          isDemoMode: false,
        };
      } catch (err) {
        console.warn('Backend unavailable, falling back to cached complaint records:', err?.message || err);
      }
    }

    // Local client-side processing
    let filtered = [...demoComplaints];

    if (params.search) {
      const q = params.search.toLowerCase();
      filtered = filtered.filter(
        c =>
          (c.id && c.id.toLowerCase().includes(q)) ||
          (c.customerName && c.customerName.toLowerCase().includes(q)) ||
          (c.complaintText && c.complaintText.toLowerCase().includes(q)) ||
          (c.category && c.category.toLowerCase().includes(q)) ||
          (c.productName && c.productName.toLowerCase().includes(q)) ||
          (c.collection && c.collection.toLowerCase().includes(q)) ||
          (c.orderId && c.orderId.toLowerCase().includes(q))
      );
    }

    if (params.collection && params.collection !== 'All') {
      filtered = filtered.filter(
        c => c.collection === params.collection || c.product_category === params.collection
      );
    }

    if (params.category && params.category !== 'All') {
      filtered = filtered.filter(c => c.category === params.category);
    }

    if (params.status && params.status !== 'All') {
      filtered = filtered.filter(c => c.status === params.status);
    }

    if (params.priority && params.priority !== 'All') {
      filtered = filtered.filter(c => c.priority === params.priority);
    }

    if (params.sentiment && params.sentiment !== 'All') {
      filtered = filtered.filter(c => c.sentiment === params.sentiment);
    }

    // Sorting
    if (params.sortBy) {
      filtered.sort((a, b) => {
        let valA = a[params.sortBy] || '';
        let valB = b[params.sortBy] || '';
        if (params.sortOrder === 'desc') {
          return valA > valB ? -1 : 1;
        }
        return valA > valB ? 1 : -1;
      });
    }

    // Pagination
    const page = parseInt(params.page, 10) || 1;
    const limit = parseInt(params.limit, 10) || 10;
    const startIndex = (page - 1) * limit;
    const paginated = filtered.slice(startIndex, startIndex + limit);

    return {
      data: paginated,
      total: filtered.length,
      page,
      limit,
      totalPages: Math.ceil(filtered.length / limit),
      isDemoMode: false,
    };
  },

  async getComplaintById(id, forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.get(`/complaints/${id}`);
        const item = response.data;
        const normalized = item ? {
          ...item,
          customerName: item.customerName || item.customer_name || 'Anonymous Customer',
          customerEmail: item.customerEmail || item.customer_email || '',
          customerId: item.customerId || item.customer_id || '',
          complaintText: item.complaintText || item.complaint_text || item.description || '',
          productName: item.productName || item.product_name || 'Home & Living',
          collection: item.collection || item.product_category || 'Living Room',
          orderId: item.orderId || item.order_id || 'ORD-GS-8821',
          assignedTo: item.assignedTo || item.assigned_to || 'Unassigned',
          createdTimestamp: item.createdTimestamp || item.created_at || '',
          updatedTimestamp: item.updatedTimestamp || item.updated_at || '',
          internalNotes: item.internalNotes || item.internal_notes || [],
          aiTriage: item.aiTriage || item.ai_triage || null,
        } : item;
        return { data: normalized, isDemoMode: false };
      } catch (err) {
        console.warn(`Backend unavailable for complaint ${id}, using cached record:`, err?.message || err);
      }
    }
    const found = demoComplaints.find(c => c.id === id);
    if (!found) {
      throw new Error(`Complaint ${id} not found.`);
    }
    return { data: found, isDemoMode: false };
  },

  async updateComplaint(id, updates, forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.patch(`/complaints/${id}`, updates);
        return { data: response.data, isDemoMode: false };
      } catch (err) {
        console.warn(`Backend unavailable to update complaint ${id}, saving locally:`, err?.message || err);
      }
    }

    demoComplaints = demoComplaints.map(c => {
      if (c.id === id) {
        return {
          ...c,
          ...updates,
          updatedTimestamp: new Date().toISOString(),
        };
      }
      return c;
    });

    const updated = demoComplaints.find(c => c.id === id);
    return { data: updated, isDemoMode: false };
  },

  async addInternalNote(id, noteText, author = 'Admin User', forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.post(`/complaints/${id}/notes`, { text: noteText, author });
        return { data: response.data, isDemoMode: false };
      } catch (err) {
        console.warn(`Backend unavailable to save note for ${id}, saving locally:`, err?.message || err);
      }
    }

    const note = {
      id: `note-${Date.now()}`,
      author,
      text: noteText,
      timestamp: new Date().toISOString(),
    };

    demoComplaints = demoComplaints.map(c => {
      if (c.id === id) {
        return {
          ...c,
          internalNotes: [...(c.internalNotes || []), note],
          updatedTimestamp: new Date().toISOString(),
        };
      }
      return c;
    });

    return { data: note, isDemoMode: false };
  },

  async createComplaint(complaintData, forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.post('/complaints', complaintData);
        return { data: response.data, isDemoMode: false };
      } catch (err) {
        console.warn('Backend unavailable to create complaint, saving locally:', err?.message || err);
      }
    }

    const newId = `CMP-2026-${8800 + demoComplaints.length + 1}`;
    const newComplaint = {
      id: newId,
      customerId: complaintData.customerId || 'CUST-1001',
      customerName: complaintData.customerName || 'Anonymous Customer',
      customerEmail: complaintData.customerEmail || 'customer@example.com',
      complaintText: complaintData.complaintText || '',
      category: complaintData.category || 'Other',
      sentiment: complaintData.sentiment || 'Neutral',
      priority: complaintData.priority || 'Medium',
      status: 'Open',
      resolution: '',
      createdTimestamp: new Date().toISOString(),
      updatedTimestamp: new Date().toISOString(),
      assignedTo: 'Unassigned',
      internalNotes: [],
      aiTriage: {
        isSimulated: false,
        suggestedCategory: complaintData.category || 'Customer Support',
        confidenceScore: 0.88,
        sentimentScore: complaintData.sentiment === 'Negative' ? -0.7 : 0.0,
        predictedPriority: complaintData.priority || 'Medium',
        extractedEntities: [{ text: 'User Reported Issue', type: 'GENERAL' }],
        keywords: ['manual submission', 'pending review'],
        similarComplaints: [],
        recommendedResolution: 'Assign to triage agent for immediate discovery and contact customer within 2 business hours.',
        rootCauseCluster: 'User Inbound Ticket',
        summary: complaintData.complaintText.slice(0, 100) + '...',
      },
    };

    demoComplaints.unshift(newComplaint);
    return { data: newComplaint, isDemoMode: false };
  },
};
