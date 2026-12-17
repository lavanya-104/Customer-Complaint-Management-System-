import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { ShieldAlert, Plus, FileText } from 'lucide-react';
import ComplaintCard from '../components/ComplaintCard';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import Button from '../components/Button';
import { complaintAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function Complaints() {
  const { isAuthenticated } = useAuth();
  const [complaints, setComplaints] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    async function fetchComplaints() {
      setIsLoading(true);
      setError('');
      try {
        const data = await complaintAPI.getMyComplaints();
        if (Array.isArray(data)) {
          setComplaints(data);
        }
      } catch (err) {
        setComplaints([]);
        if (!isAuthenticated) {
          setError('Please sign in to view your complaint history.');
        } else {
          setError(err.message || 'Failed to retrieve complaints. Please check your connection.');
        }
      } finally {
        setIsLoading(false);
      }
    }

    fetchComplaints();
  }, [isAuthenticated]);

  return (
    <div className="page-wrapper">
      <div className="container" style={{ maxWidth: 840 }}>
        {/* Page Header with CTA */}
        <div className="page-header">
          <div className="page-header-actions">
            <div>
              <span
                style={{
                  textTransform: 'uppercase',
                  fontSize: '0.78rem',
                  fontWeight: 700,
                  letterSpacing: '0.1em',
                  color: 'var(--primary)',
                }}
              >
                Customer Service
              </span>
              <h1 style={{ marginTop: 4 }}>My Complaints</h1>
              <p className="subtitle">
                Track status updates, reviews, and resolutions for your reported concerns.
              </p>
            </div>

            <Link to="/complaints/new" className="btn btn-primary">
              <Plus size={16} />
              Raise New Complaint
            </Link>
          </div>
        </div>

        {error && (
          <div
            style={{
              padding: '16px 20px',
              marginBottom: 24,
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'rgba(239, 68, 68, 0.08)',
              border: '1px solid rgba(239, 68, 68, 0.25)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 16,
            }}
          >
            <span style={{ color: '#DC2626', fontSize: '0.9rem' }}>{error}</span>
            <Link to="/login" className="btn btn-outline btn-sm" style={{ flexShrink: 0 }}>
              Sign In
            </Link>
          </div>
        )}

        {/* Complaints List / Empty State */}
        {isLoading ? (
          <LoadingState count={3} />
        ) : complaints && complaints.length > 0 ? (
          <div>
            {complaints.map((complaint) => (
              <ComplaintCard key={complaint.id} complaint={complaint} />
            ))}
          </div>
        ) : (
          <EmptyState
            icon={FileText}
            title="No complaints found."
            description="You do not have any active or resolved complaints on record. If you experience an issue with an order or product, you can raise a complaint at any time."
            actionLabel="Raise a Complaint"
            actionLink="/complaints/new"
          />
        )}
      </div>
    </div>
  );
}
