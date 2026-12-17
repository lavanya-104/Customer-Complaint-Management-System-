import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { complaintsService } from '../services/complaintsService';
import ComplaintFilters from '../components/complaints/ComplaintFilters';
import ComplaintTable from '../components/complaints/ComplaintTable';
import ComplaintDrawer from '../components/complaints/ComplaintDrawer';
import ErrorAlert from '../components/common/ErrorAlert';
import { exportToCsv } from '../utils/exportCsv';

export default function ComplaintsPage() {
  const { isDemoMode, globalSearch, refreshTrigger } = useApp();
  const [searchParams, setSearchParams] = useSearchParams();

  // Filters State
  const [filters, setFilters] = useState({
    search: searchParams.get('search') || globalSearch || '',
    collection: searchParams.get('collection') || 'All',
    category: searchParams.get('category') || 'All',
    status: searchParams.get('status') || 'All',
    priority: searchParams.get('priority') || 'All',
    sentiment: searchParams.get('sentiment') || 'All',
  });

  // Sorting & Pagination
  const [sortBy, setSortBy] = useState('createdTimestamp');
  const [sortOrder, setSortOrder] = useState('desc');
  const [page, setPage] = useState(1);
  const [limit] = useState(8);

  // Data State
  const [complaints, setComplaints] = useState([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  // Selected complaint for drawer
  const [selectedComplaint, setSelectedComplaint] = useState(null);

  // Update filter from search input or topbar
  useEffect(() => {
    if (globalSearch && globalSearch !== filters.search) {
      setFilters(prev => ({ ...prev, search: globalSearch }));
      setPage(1);
    }
  }, [globalSearch]);

  const loadComplaints = async (isBackground = false) => {
    if (!isBackground) setIsLoading(true);
    setError(null);
    try {
      const res = await complaintsService.getComplaints(
        {
          ...filters,
          sortBy,
          sortOrder,
          page,
          limit,
        },
        isDemoMode
      );
      setComplaints(res.data);
      setTotal(res.total);

      // Check if URL specifies a complaint ID to auto-open
      const urlId = searchParams.get('id');
      if (urlId && !selectedComplaint) {
        const found = res.data.find(c => c.id === urlId);
        if (found) setSelectedComplaint(found);
      }
    } catch (err) {
      if (!isBackground) {
        setError(err.message || 'Failed to fetch complaints.');
      }
    } finally {
      if (!isBackground) setIsLoading(false);
    }
  };

  useEffect(() => {
    loadComplaints(false);

    // Live background polling so newly submitted complaints appear automatically
    const timer = setInterval(() => {
      loadComplaints(true);
    }, 4000);

    return () => clearInterval(timer);
  }, [filters, sortBy, sortOrder, page, isDemoMode, refreshTrigger]);

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
    setPage(1);
  };

  const handleResetFilters = () => {
    setFilters({
      search: '',
      collection: 'All',
      category: 'All',
      status: 'All',
      priority: 'All',
      sentiment: 'All',
    });
    setPage(1);
  };

  const handleSort = (field) => {
    if (sortBy === field) {
      setSortOrder(prev => (prev === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortBy(field);
      setSortOrder('asc');
    }
    setPage(1);
  };

  const handleExportCsv = () => {
    exportToCsv('ResolveAI_Complaints', complaints);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h2 className="text-xl sm:text-2xl font-display font-bold text-forest">
            Complaints Management
          </h2>
          <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
            Filter, prioritize, triage, and commit customer resolutions with real-time NLP diagnostics.
          </p>
        </div>
      </div>

      {/* Error alert */}
      {error && (
        <ErrorAlert
          title="Error Loading Complaints"
          message={error}
          onRetry={loadComplaints}
        />
      )}

      {/* Filters Card */}
      <ComplaintFilters
        filters={filters}
        onFilterChange={handleFilterChange}
        onResetFilters={handleResetFilters}
        onExportCsv={handleExportCsv}
        totalResults={total}
      />

      {/* Complaints Table */}
      <ComplaintTable
        complaints={complaints}
        isLoading={isLoading}
        sortBy={sortBy}
        sortOrder={sortOrder}
        onSort={handleSort}
        page={page}
        limit={limit}
        total={total}
        onPageChange={(newPage) => setPage(newPage)}
        onSelectComplaint={(c) => setSelectedComplaint(c)}
      />

      {/* Detail Drawer */}
      {selectedComplaint && (
        <ComplaintDrawer
          complaint={selectedComplaint}
          onClose={() => setSelectedComplaint(null)}
          onUpdated={() => loadComplaints()}
        />
      )}
    </div>
  );
}
