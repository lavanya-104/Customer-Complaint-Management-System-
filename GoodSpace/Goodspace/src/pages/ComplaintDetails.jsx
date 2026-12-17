import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, FileText, Calendar, Tag, Package, Check, Clock, MessageSquare } from 'lucide-react';
import StatusBadge from '../components/StatusBadge';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import { complaintAPI } from '../services/api';

export default function ComplaintDetails() {
  const { id } = useParams();
  const [complaint, setComplaint] = useState(null); // Dynamic data, no fake data
  const [isLoading, setIsLoading] = useState(true);

  const timelineSteps = [
    { key: 'submitted', label: 'Submitted' },
    { key: 'review', label: 'Under Review' },
    { key: 'resolved', label: 'Resolved' },
  ];

  useEffect(() => {
    async function fetchComplaintDetails() {
      setIsLoading(true);
      try {
        const data = await complaintAPI.getComplaintById(id);
        setComplaint(data);
      } catch (err) {
        // Backend not yet connected
        setComplaint(null);
      } finally {
        setIsLoading(false);
      }
    }

    fetchComplaintDetails();
  }, [id]);

  if (isLoading) {
    return (
      <div className="page-wrapper container">
        <LoadingState type="spinner" message="Loading complaint record..." />
      </div>
    );
  }

  // Graceful empty state when complaint record is not yet found or backend is offline
  if (!complaint) {
    return (
      <div className="page-wrapper container" style={{ maxWidth: 760 }}>
        <div style={{ marginBottom: 24 }}>
          <Link to="/complaints" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to Complaints
          </Link>
        </div>

        <EmptyState
          icon={FileText}
          title="Complaint ticket not found"
          description={`The complaint ticket #${id} could not be retrieved from the support server. Please check the ticket number.`}
          actionLabel="View All Complaints"
          actionLink="/complaints"
        />
      </div>
    );
  }

  // Determine current timeline step
  const normStatus = (complaint.status || 'submitted').toLowerCase();
  let currentStepIndex = 0;
  if (normStatus.includes('review') || normStatus.includes('investigat') || normStatus.includes('progress')) {
    currentStepIndex = 1;
  } else if (normStatus.includes('resolve') || normStatus.includes('close') || normStatus.includes('complete')) {
    currentStepIndex = 2;
  }

  return (
    <div className="page-wrapper">
      <div className="container" style={{ maxWidth: 840 }}>
        {/* Navigation Breadcrumb */}
        <div style={{ marginBottom: 24 }}>
          <Link to="/complaints" className="btn btn-ghost btn-sm" style={{ paddingLeft: 0 }}>
            <ArrowLeft size={16} />
            Back to My Complaints
          </Link>
        </div>

        {/* Header Card */}
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: 28,
            marginBottom: 24,
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: 12,
              paddingBottom: 20,
              borderBottom: '1px solid var(--surface-secondary-border)',
            }}
          >
            <div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-light)', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
                Customer Support Ticket
              </span>
              <h2 style={{ fontSize: '1.45rem', marginTop: 2 }}>
                Complaint #{complaint.complaintNumber || complaint.id}
              </h2>
              <div style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: 4 }}>
                Submitted on {complaint.date || 'Recent'}
              </div>
            </div>

            <StatusBadge status={complaint.status || 'Submitted'} />
          </div>

          {/* Status Timeline: Submitted → Under Review → Resolved */}
          <div style={{ padding: '24px 0 12px' }}>
            <div className="timeline">
              {timelineSteps.map((step, idx) => {
                const isCompleted = currentStepIndex >= idx;
                const isActive = currentStepIndex === idx;

                return (
                  <div
                    key={step.key}
                    className={`timeline-step ${isCompleted ? 'completed' : ''} ${isActive ? 'active' : ''}`}
                  >
                    <div className="timeline-node">
                      {isCompleted ? <Check size={14} strokeWidth={3} /> : idx + 1}
                    </div>
                    <span className="timeline-label">{step.label}</span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Complaint Information */}
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: 28,
            marginBottom: 24,
          }}
        >
          <h3 style={{ fontSize: '1.15rem', marginBottom: 20 }}>Complaint Details</h3>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
              gap: 18,
              paddingBottom: 20,
              borderBottom: '1px solid var(--surface-secondary-soft)',
              marginBottom: 20,
            }}
          >
            <div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>
                Category
              </div>
              <div style={{ fontWeight: 600, marginTop: 4, color: 'var(--text-main)' }}>
                {complaint.category || 'General Issue'}
              </div>
            </div>

            <div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>
                Related Order
              </div>
              <div style={{ fontWeight: 600, marginTop: 4 }}>
                {complaint.orderId ? (
                  <Link to={`/orders/${complaint.orderId}`} style={{ color: 'var(--primary)' }}>
                    Order #{complaint.orderId}
                  </Link>
                ) : (
                  <span style={{ color: 'var(--text-muted)' }}>Not specified</span>
                )}
              </div>
            </div>

            <div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>
                Product
              </div>
              <div style={{ fontWeight: 600, marginTop: 4, color: 'var(--text-main)' }}>
                {complaint.productName || 'General service inquiry'}
              </div>
            </div>
          </div>

          <div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-light)', textTransform: 'uppercase', marginBottom: 8 }}>
              Complaint Description
            </div>
            <p
              style={{
                fontSize: '0.94rem',
                lineHeight: 1.7,
                color: 'var(--text-main)',
                backgroundColor: 'var(--bg-primary)',
                padding: '16px 20px',
                borderRadius: 'var(--radius-sm)',
                border: '1px solid var(--surface-secondary-border)',
                margin: 0,
              }}
            >
              {complaint.description || 'No description provided.'}
            </p>
          </div>
        </div>

        {/* Resolution Section (Clean empty section ready for organization's future response) */}
        <div
          className="card"
          style={{
            backgroundColor: '#FFFFFF',
            padding: 28,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 16 }}>
            <MessageSquare size={18} color="var(--primary)" />
            <h3 style={{ fontSize: '1.15rem', margin: 0 }}>Official Resolution</h3>
          </div>

          {complaint.resolution ? (
            <div
              style={{
                padding: '18px 22px',
                backgroundColor: 'var(--status-resolved-bg)',
                borderRadius: 'var(--radius-sm)',
                border: '1px solid rgba(36, 107, 70, 0.2)',
              }}
            >
              <div style={{ fontWeight: 600, color: 'var(--status-resolved-text)', marginBottom: 6 }}>
                Resolution from Support Team:
              </div>
              <p style={{ margin: 0, color: '#1B472E', fontSize: '0.92rem', lineHeight: 1.6 }}>
                {complaint.resolution}
              </p>
            </div>
          ) : (
            <div
              style={{
                padding: '24px',
                backgroundColor: 'var(--bg-primary)',
                borderRadius: 'var(--radius-sm)',
                border: '1px dashed var(--surface-secondary-border)',
                textAlign: 'center',
                color: 'var(--text-muted)',
              }}
            >
              <Clock size={24} color="var(--surface-secondary)" style={{ margin: '0 auto 10px' }} />
              <div style={{ fontWeight: 600, fontSize: '0.92rem', marginBottom: 4, color: 'var(--text-main)' }}>
                No resolution recorded yet
              </div>
              <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                Our team is currently evaluating your ticket. You will receive an email notification and
                status update as soon as the review concludes.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
