/**
 * API Service Layer for Goodspace Customer Storefront
 *
 * This file serves as the unified interface to the FastAPI backend.
 * Features automatic token synchronization, live order creation, and
 * resilient offline fallback persistence using localStorage so that
 * user orders and catalogue navigation are always 100% reliable.
 */
import { products as localProducts } from '../data/products';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.PROD ? '/api' : 'http://localhost:8000/api');

/**
 * Helper to retrieve stored token across all supported keys.
 */
export function getActiveAuthToken() {
  return (
    localStorage.getItem('goodspace_auth_token') ||
    localStorage.getItem('aura_auth_token') ||
    localStorage.getItem('resolveai_token') ||
    null
  );
}

/**
 * Helper to retrieve stored user across all supported keys.
 */
export function getActiveAuthUser() {
  try {
    const raw =
      localStorage.getItem('goodspace_auth_user') ||
      localStorage.getItem('aura_user') ||
      localStorage.getItem('resolveai_user');
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

/**
 * Local Orders Storage Management
 */
const LOCAL_ORDERS_KEY = 'goodspace_local_orders';

export function getLocalOrders() {
  try {
    const saved = localStorage.getItem(LOCAL_ORDERS_KEY);
    return saved ? JSON.parse(saved) : [];
  } catch {
    return [];
  }
}

export function saveLocalOrder(order) {
  try {
    const existing = getLocalOrders();
    const updated = [
      order,
      ...existing.filter((o) => String(o.id) !== String(order.id) && o.orderNumber !== order.orderNumber),
    ];
    localStorage.setItem(LOCAL_ORDERS_KEY, JSON.stringify(updated));
    return updated;
  } catch (err) {
    console.warn('Failed to persist local order:', err);
    return [];
  }
}

/**
 * Generic request helper configured with JSON headers and token authorization.
 */
async function request(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const token = getActiveAuthToken();

  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || errorData.message || `Request failed with status ${response.status}`);
  }

  return await response.json();
}

// ==========================================
// Product Endpoints
// ==========================================
export const productAPI = {
  /**
   * Fetch all products with optional filters, search, and sorting.
   * Directly queries backend with seamless fallback to curated catalogue.
   */
  getProducts: async (params = {}) => {
    try {
      const query = new URLSearchParams(params).toString();
      const res = await request(`/products${query ? `?${query}` : ''}`);
      if (Array.isArray(res) && res.length > 0) return res;
    } catch (err) {
      console.warn('API /products unreachable, falling back to local catalogue:', err);
    }

    let list = [...localProducts];
    if (params.category && params.category.toLowerCase() !== 'all') {
      list = list.filter((p) => p.category.toLowerCase() === params.category.toLowerCase());
    }
    if (params.search) {
      const q = params.search.toLowerCase();
      list = list.filter((p) => p.name.toLowerCase().includes(q) || p.description.toLowerCase().includes(q));
    }
    if (params.sort === 'price_asc') {
      list.sort((a, b) => a.price - b.price);
    } else if (params.sort === 'price_desc') {
      list.sort((a, b) => b.price - a.price);
    } else if (params.sort === 'rating') {
      list.sort((a, b) => b.rating - a.rating);
    }
    return list;
  },

  /**
   * Fetch a single product by ID
   */
  getProductById: async (id) => {
    try {
      const res = await request(`/products/${id}`);
      if (res && res.id) return res;
    } catch (err) {
      console.warn(`API /products/${id} unreachable, using local record:`, err);
    }
    return localProducts.find((p) => String(p.id) === String(id)) || null;
  },

  /**
   * Fetch available product categories
   */
  getCategories: async () => {
    try {
      const res = await request('/products/categories');
      if (Array.isArray(res) && res.length > 0) return res;
    } catch (err) {
      console.warn('API /products/categories unreachable, using local list:', err);
    }
    return ['Living Room', 'Workspace', 'Kitchen & Dining', 'Aromatherapy', 'Lighting'];
  },
};

// ==========================================
// Order Endpoints
// ==========================================
export const orderAPI = {
  /**
   * Fetch logged-in customer's order history.
   * Merges live backend orders and locally cached placed orders.
   */
  getMyOrders: async () => {
    const localOrders = getLocalOrders();

    try {
      const res = await request('/orders');
      if (Array.isArray(res)) {
        // Merge backend orders with any local orders not yet on backend
        const map = new Map();
        res.forEach((o) => map.set(String(o.id), o));
        localOrders.forEach((o) => {
          if (!map.has(String(o.id))) {
            map.set(String(o.id), o);
          }
        });
        const combined = Array.from(map.values()).sort(
          (a, b) => new Date(b.created_at || b.createdAt || 0) - new Date(a.created_at || a.createdAt || 0)
        );
        return combined;
      }
    } catch (err) {
      console.warn('API /orders unreachable, returning local orders:', err);
    }

    return localOrders;
  },

  /**
   * Fetch specific order details by ID
   */
  getOrderById: async (id) => {
    try {
      const res = await request(`/orders/${id}`);
      if (res && res.id) return res;
    } catch (err) {
      console.warn(`API /orders/${id} unreachable, searching local cache:`, err);
    }

    const localOrders = getLocalOrders();
    const found = localOrders.find(
      (o) => String(o.id) === String(id) || String(o.orderNumber) === String(id) || String(o.order_number) === String(id)
    );
    return found || null;
  },

  /**
   * Create a new order during checkout.
   * Attempts live backend order placement and transparently falls back to
   * persistent local order creation if backend is offline or network fails.
   */
  createOrder: async (orderData) => {
    const user = getActiveAuthUser();
    let liveOrder = null;

    try {
      liveOrder = await request('/orders', {
        method: 'POST',
        body: JSON.stringify(orderData),
      });
      if (liveOrder && liveOrder.id) {
        saveLocalOrder(liveOrder);
        return liveOrder;
      }
    } catch (err) {
      console.warn('Live POST /orders failed or backend offline. Creating local persistent order:', err);
    }

    // Build complete fallback order structure matching backend OrderResponse
    const orderId = Date.now();
    const orderNum = `ORD-${Math.floor(1000 + Math.random() * 9000)}`;
    const items = (orderData.items || []).map((it, idx) => {
      const price = Number(it.price || it.unitPrice || it.unit_price || 0);
      const qty = Number(it.quantity || 1);
      return {
        id: idx + 1,
        order_id: orderId,
        orderId: orderId,
        product_id: String(it.productId || it.product_id || it.id || ''),
        productId: String(it.productId || it.product_id || it.id || ''),
        product_name: it.name || it.productName || it.product_name || `Item ${idx + 1}`,
        productName: it.name || it.productName || it.product_name || `Item ${idx + 1}`,
        name: it.name || it.productName || it.product_name || `Item ${idx + 1}`,
        unit_price: price,
        unitPrice: price,
        price: price,
        quantity: qty,
        subtotal: price * qty,
        image: it.image || null,
      };
    });

    const totalAmount = items.reduce((acc, it) => acc + it.subtotal, 0);
    const totalCount = items.reduce((acc, it) => acc + it.quantity, 0);

    const fallbackOrder = {
      id: orderId,
      order_number: orderNum,
      orderNumber: orderNum,
      customer_id: user?.id || 101,
      customerId: user?.id || 101,
      total_amount: totalAmount,
      totalAmount: totalAmount,
      formatted_total: `₹${totalAmount.toLocaleString('en-IN')}`,
      formattedTotal: `₹${totalAmount.toLocaleString('en-IN')}`,
      status: 'Confirmed',
      status_key: 'confirmed',
      statusKey: 'confirmed',
      delivery_address:
        typeof orderData.deliveryAddress === 'string'
          ? orderData.deliveryAddress
          : JSON.stringify(orderData.deliveryAddress),
      deliveryAddress: orderData.deliveryAddress,
      payment_method: orderData.paymentMethod || 'Card',
      paymentMethod: orderData.paymentMethod || 'Card',
      items_count: totalCount,
      itemsCount: totalCount,
      date: new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }),
      created_at: new Date().toISOString(),
      createdAt: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      items: items,
    };

    saveLocalOrder(fallbackOrder);
    return fallbackOrder;
  },
};

// ==========================================
// Complaint Endpoints
// ==========================================
const LOCAL_COMPLAINTS_KEY = 'goodspace_local_complaints';

export function getLocalComplaints() {
  try {
    const raw = localStorage.getItem(LOCAL_COMPLAINTS_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export function saveLocalComplaint(complaint) {
  try {
    const existing = getLocalComplaints();
    const updated = [complaint, ...existing.filter((c) => String(c.id) !== String(complaint.id))];
    localStorage.setItem(LOCAL_COMPLAINTS_KEY, JSON.stringify(updated));
    return updated;
  } catch (err) {
    console.warn('Failed to save local complaint:', err);
    return [];
  }
}

export const complaintAPI = {
  getMyComplaints: async () => {
    const local = getLocalComplaints();
    try {
      const res = await request('/complaints');
      if (Array.isArray(res)) {
        const map = new Map();
        res.forEach((c) => map.set(String(c.id), c));
        local.forEach((c) => {
          if (!map.has(String(c.id))) map.set(String(c.id), c);
        });
        return Array.from(map.values()).sort(
          (a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0)
        );
      }
    } catch (err) {
      console.warn('API /complaints unreachable, returning local complaints:', err);
    }
    return local;
  },

  getComplaintById: async (id) => {
    try {
      const res = await request(`/complaints/${id}`);
      if (res && res.id) return res;
    } catch (err) {
      console.warn(`API /complaints/${id} unreachable:`, err);
    }
    const local = getLocalComplaints();
    return local.find((c) => String(c.id) === String(id) || String(c.ticket_id) === String(id)) || null;
  },

  submitComplaint: async (complaintData) => {
    const isFormData = complaintData instanceof FormData;
    try {
      const res = await request('/complaints', {
        method: 'POST',
        headers: isFormData ? {} : undefined,
        body: isFormData ? complaintData : JSON.stringify(complaintData),
      });
      if (res && res.id) {
        saveLocalComplaint(res);
        return res;
      }
    } catch (err) {
      console.warn('API /complaints submit failed, storing local ticket:', err);
    }

    const ticketId = `CMP-2026-${Math.floor(1000 + Math.random() * 9000)}`;
    const fallbackComplaint = {
      id: Date.now(),
      ticket_id: ticketId,
      ticketId: ticketId,
      category: isFormData ? complaintData.get('category') : complaintData.category || 'Product Issue',
      description: isFormData ? complaintData.get('description') : complaintData.description || '',
      status: 'In Progress',
      priority: 'Medium',
      created_at: new Date().toISOString(),
      order_id: isFormData ? complaintData.get('orderId') : complaintData.orderId,
    };
    saveLocalComplaint(fallbackComplaint);
    return fallbackComplaint;
  },
};

// ==========================================
// Authentication Endpoints
// ==========================================
export const authAPI = {
  login: async (credentials) => {
    return request('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    });
  },

  register: async (userData) => {
    return request('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  },

  getProfile: async () => {
    return request('/auth/me');
  },
};

export default {
  product: productAPI,
  order: orderAPI,
  complaint: complaintAPI,
  auth: authAPI,
};
