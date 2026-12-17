import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { customersService } from '../services/customersService';
import { complaintsService } from '../services/complaintsService';
import CustomerTable from '../components/customers/CustomerTable';
import CustomerDrawer from '../components/customers/CustomerDrawer';
import ComplaintDrawer from '../components/complaints/ComplaintDrawer';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import { Search, Users, RotateCcw } from 'lucide-react';
import Button from '../components/common/Button';

export default function CustomersPage() {
  const { isDemoMode } = useApp();

  const [search, setSearch] = useState('');
  const [tierFilter, setTierFilter] = useState('All');
  const [customers, setCustomers] = useState([]);
  const [allComplaints, setAllComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [selectedCustomer, setSelectedCustomer] = useState(null);
  const [selectedComplaint, setSelectedComplaint] = useState(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [custRes, compRes] = await Promise.all([
        customersService.getCustomers({ search }, isDemoMode),
        complaintsService.getComplaints({ limit: 100 }, isDemoMode)
      ]);
      setCustomers(custRes.data);
      setAllComplaints(compRes.data);
    } catch (err) {
      setError(err.message || 'Failed to load customer profiles.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [search, isDemoMode]);

  const filteredCustomers = customers.filter(c => {
    if (tierFilter !== 'All' && c.tier !== tierFilter) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h2 className="text-xl sm:text-2xl font-display font-bold text-forest">
            Customer Directory & Dispute History
          </h2>
          <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
            360-degree customer intelligence, lifetime spend, dispute frequency, and loyalty impact.
          </p>
        </div>
      </div>

      {error && (
        <ErrorAlert
          title="Error Loading Customers"
          message={error}
          onRetry={loadData}
        />
      )}

      {/* Search and Filters */}
      <div className="bg-white rounded-2xl p-4 sm:p-5 border border-lavender/60 shadow-subtle flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            placeholder="Search customers by name, email, or customer ID..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200"
          />
        </div>

        <div className="flex items-center space-x-3">
          <select
            value={tierFilter}
            onChange={(e) => setTierFilter(e.target.value)}
            className="px-3 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-gray-800"
          >
            <option value="All">All Customer Tiers</option>
            <option value="VIP">VIP</option>
            <option value="Loyalty Gold">Loyalty Gold</option>
            <option value="Standard">Standard</option>
          </select>

          <Button
            variant="outline"
            size="sm"
            icon={RotateCcw}
            onClick={() => {
              setSearch('');
              setTierFilter('All');
            }}
          >
            Reset
          </Button>
        </div>
      </div>

      {/* Customer Table */}
      {loading ? (
        <div className="p-16 bg-white rounded-2xl border border-lavender text-center">
          <LoadingSpinner message="Loading customer profiles..." />
        </div>
      ) : (
        <CustomerTable
          customers={filteredCustomers}
          onSelectCustomer={(c) => setSelectedCustomer(c)}
        />
      )}

      {/* Customer Drawer */}
      {selectedCustomer && (
        <CustomerDrawer
          customer={selectedCustomer}
          complaints={allComplaints}
          onClose={() => setSelectedCustomer(null)}
          onSelectComplaint={(complaint) => {
            setSelectedComplaint(complaint);
          }}
        />
      )}

      {/* Sub-drawer to view complaint directly from customer drawer */}
      {selectedComplaint && (
        <ComplaintDrawer
          complaint={selectedComplaint}
          onClose={() => setSelectedComplaint(null)}
          onUpdated={() => loadData()}
        />
      )}
    </div>
  );
}
