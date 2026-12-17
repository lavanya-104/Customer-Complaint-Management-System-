import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { ShieldAlert, UploadCloud, File, X, ArrowLeft, Info } from 'lucide-react';
import Button from '../components/Button';
import { complaintAPI, orderAPI, productAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function RaiseComplaint() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const prefilledOrderId = searchParams.get('orderId') || '';

  // Form states
  const [orderId, setOrderId] = useState(prefilledOrderId);
  const [productId, setProductId] = useState('');
  const [category, setCategory] = useState('');
  const [description, setDescription] = useState('');
  const [attachment, setAttachment] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Dropdown options (Orders and Products loaded from backend)
  const [ordersList, setOrdersList] = useState([]);
  const [productsList, setProductsList] = useState([]);

  // Frontend complaint categories
  const categories = [
    'Payment Issue',
    'Delivery Issue',
    'Product Issue',
    'Refund Issue',
    'Account Issue',
    'Other',
  ];

  useEffect(() => {
    // Load customer's orders if available
    async function loadCustomerOrders() {
      try {
        const orders = await orderAPI.getMyOrders();
        if (Array.isArray(orders)) {
          setOrdersList(orders);
        }
      } catch (err) {
        setOrdersList([]);
      }
    }

    // Load available products for selection
    async function loadAvailableProducts() {
      try {
        const prods = await productAPI.getProducts();
        if (Array.isArray(prods)) {
          setProductsList(prods);
        }
      } catch (err) {
        setProductsList([]);
      }
    }

    loadCustomerOrders();
    loadAvailableProducts();
  }, []);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setAttachment(e.target.files[0]);
    }
  };

  const handleRemoveFile = () => {
    setAttachment(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!category) {
      setError('Please select a complaint category.');
      return;
    }
    if (!description.trim()) {
      setError('Please enter a description of your issue.');
      return;
    }

    setError('');
    setIsSubmitting(true);

    try {
      let parsedOrderId = undefined;
      if (orderId) {
        const digits = String(orderId).replace(/\D/g, '');
        if (digits) parsedOrderId = parseInt(digits, 10);
      }

      const payload = {
        category,
        description: description.trim(),
        orderId: parsedOrderId,
        productId: productId || undefined,
        customerName: user?.name || user?.fullName || 'Aarav Sharma',
        customerEmail: user?.email || 'aarav.sharma@example.com',
        customerId: user?.id || 1,
      };
      const res = await complaintAPI.submitComplaint(payload);
      setIsSubmitting(false);
      navigate('/complaints/submitted', { state: { complaint: res } });
    } catch (err) {
      setIsSubmitting(false);
      setError(err.message || 'Failed to submit complaint. Please check your connection or login status.');
    }
  };

  return (
    <div className="page-wrapper">
      <div className="container" style={{ maxWidth: 720 }}>
        {/* Navigation Breadcrumb */}
        <div style={{ marginBottom: 24 }}>
          <Link to="/complaints" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to Complaints
          </Link>
        </div>

        {/* Page Header */}
        <div className="page-header">
          <span
            style={{
              textTransform: 'uppercase',
              fontSize: '0.78rem',
              fontWeight: 700,
              letterSpacing: '0.1em',
              color: 'var(--primary)',
            }}
          >
            Resolution Center
          </span>
          <h1 style={{ marginTop: 4 }}>Raise a Complaint</h1>
          <p className="subtitle">
            Submit your concern directly to our support desk. We investigate and resolve every submission promptly.
          </p>
        </div>

        {/* Notice Card */}
        <div
          style={{
            display: 'flex',
            alignItems: 'flex-start',
            gap: 12,
            padding: '14px 18px',
            backgroundColor: 'var(--bg-subtle)',
            borderRadius: 'var(--radius-sm)',
            border: '1px solid var(--surface-secondary-border)',
            marginBottom: 28,
            fontSize: '0.88rem',
            color: 'var(--text-main)',
          }}
        >
          <Info size={18} color="var(--primary)" style={{ flexShrink: 0, marginTop: 2 }} />
          <span>
            Please provide accurate details regarding the order or product in question.
            Your ticket will enter our automated review and triage system.
          </span>
        </div>

        {/* Form Card */}
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: '36px 32px',
            borderRadius: 'var(--radius-lg)',
          }}
        >
          <form onSubmit={handleSubmit}>
            {error && (
              <div
                style={{
                  padding: '12px 16px',
                  backgroundColor: '#FDEDEC',
                  color: '#B3261E',
                  borderRadius: 'var(--radius-sm)',
                  fontSize: '0.88rem',
                  marginBottom: 20,
                }}
              >
                {error}
              </div>
            )}

            {/* Select Order Dropdown (initially empty) */}
            <div className="input-group">
              <label htmlFor="complaint-order" className="input-label">
                Select Order (Optional)
              </label>
              <select
                id="complaint-order"
                className="select-field"
                value={orderId}
                onChange={(e) => setOrderId(e.target.value)}
              >
                <option value="">
                  {prefilledOrderId ? `Selected Order #${prefilledOrderId}` : 'Select an order (No orders available)'}
                </option>
                {ordersList.map((ord) => (
                  <option key={ord.id} value={ord.id}>
                    Order #{ord.orderNumber || ord.id}
                  </option>
                ))}
              </select>
              <span className="input-hint">
                Orders will automatically populate from your customer account once loaded.
              </span>
            </div>

            {/* Select Product Dropdown (initially empty) */}
            <div className="input-group">
              <label htmlFor="complaint-product" className="input-label">
                Select Product (Optional)
              </label>
              <select
                id="complaint-product"
                className="select-field"
                value={productId}
                onChange={(e) => setProductId(e.target.value)}
              >
                <option value="">
                  {productsList.length > 0 ? 'Choose a product from catalogue...' : 'Select a product (No products available)'}
                </option>
                {productsList.map((prod) => (
                  <option key={prod.id} value={prod.id}>
                    {prod.name}
                  </option>
                ))}
              </select>
              <span className="input-hint">
                You can tie the complaint to a specific product or leave it general.
              </span>
            </div>

            {/* Complaint Category Dropdown */}
            <div className="input-group">
              <label htmlFor="complaint-category" className="input-label">
                Complaint Category <span style={{ color: 'var(--primary)' }}>*</span>
              </label>
              <select
                id="complaint-category"
                className="select-field"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                required
              >
                <option value="">Choose issue category...</option>
                {categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>

            {/* Complaint Description Textarea */}
            <div className="input-group">
              <label htmlFor="complaint-description" className="input-label">
                Complaint Description <span style={{ color: 'var(--primary)' }}>*</span>
              </label>
              <textarea
                id="complaint-description"
                className="textarea-field"
                placeholder="Describe your issue in detail. What occurred, what item was affected, and how you would prefer this resolved..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                required
                rows={5}
              />
              <span className="input-hint">
                Be as specific as possible so our support desk can address the issue efficiently.
              </span>
            </div>

            {/* Optional Attachment File Upload UI */}
            <div className="input-group" style={{ marginBottom: 32 }}>
              <label className="input-label">Attachment (Optional)</label>

              {!attachment ? (
                <label
                  style={{
                    border: '1.5px dashed var(--surface-secondary-border)',
                    borderRadius: 'var(--radius-md)',
                    padding: '28px 20px',
                    textAlign: 'center',
                    backgroundColor: 'var(--bg-primary)',
                    cursor: 'pointer',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: 8,
                    transition: 'border-color var(--transition-fast)',
                  }}
                >
                  <UploadCloud size={28} color="var(--primary)" />
                  <span style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    Click to browse or drop an image or document
                  </span>
                  <span style={{ fontSize: '0.78rem', color: 'var(--text-light)' }}>
                    PNG, JPG, PDF up to 10MB (UI simulation)
                  </span>
                  <input
                    type="file"
                    style={{ display: 'none' }}
                    onChange={handleFileChange}
                    accept="image/*,application/pdf"
                  />
                </label>
              ) : (
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '12px 16px',
                    backgroundColor: 'var(--surface-secondary-soft)',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--surface-secondary-border)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <File size={18} color="var(--primary)" />
                    <span style={{ fontSize: '0.88rem', fontWeight: 500 }}>{attachment.name}</span>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-light)' }}>
                      ({(attachment.size / 1024).toFixed(0)} KB)
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={handleRemoveFile}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: 'var(--text-light)',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                    }}
                    title="Remove attachment"
                  >
                    <X size={16} />
                  </button>
                </div>
              )}
            </div>

            {/* Submit Complaint Button */}
            <Button
              type="submit"
              variant="primary"
              size="lg"
              style={{ width: '100%' }}
              isLoading={isSubmitting}
              icon={<ShieldAlert size={18} />}
            >
              Submit Complaint
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
}
