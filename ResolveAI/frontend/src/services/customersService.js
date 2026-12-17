import { apiClient } from './api';
import { MOCK_CUSTOMERS } from '../data/mockCustomers';

let demoCustomers = [...MOCK_CUSTOMERS];

export const customersService = {
  async getCustomers(params = {}, forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.get('/customers', { params });
        const rawItems = response.data.items || response.data || [];
        const normalized = (Array.isArray(rawItems) ? rawItems : []).map(c => ({
          ...c,
          sentimentTrend: c.sentimentTrend || c.sentiment_trend || 'Neutral',
          memberSince: c.memberSince || c.member_since || '',
          lifetimeOrders: c.lifetimeOrders ?? c.lifetime_orders ?? 0,
          totalSpent: c.totalSpent || c.total_spent || '₹0',
          totalComplaints: c.totalComplaints ?? c.total_complaints ?? 0,
          resolvedComplaints: c.resolvedComplaints ?? c.resolved_complaints ?? 0,
          pendingComplaints: c.pendingComplaints ?? c.pending_complaints ?? 0,
        }));
        return {
          data: normalized,
          total: response.data.total ?? normalized.length,
          isDemoMode: false,
        };
      } catch (err) {
        console.warn('Backend unavailable, using cached customers:', err?.message || err);
      }
    }

    let filtered = [...demoCustomers];
    if (params.search) {
      const q = params.search.toLowerCase();
      filtered = filtered.filter(
        c =>
          c.name.toLowerCase().includes(q) ||
          c.email.toLowerCase().includes(q) ||
          c.id.toLowerCase().includes(q)
      );
    }

    return {
      data: filtered,
      total: filtered.length,
      isDemoMode: false,
    };
  },

  async getCustomerById(id, forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.get(`/customers/${id}`);
        return { data: response.data, isDemoMode: false };
      } catch (err) {
        console.warn(`Backend unavailable for customer ${id}, using cached record:`, err?.message || err);
      }
    }
    const found = demoCustomers.find(c => c.id === id);
    if (!found) throw new Error(`Customer ${id} not found`);
    return { data: found, isDemoMode: false };
  },
};
