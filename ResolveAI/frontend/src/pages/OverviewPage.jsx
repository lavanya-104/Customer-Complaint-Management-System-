import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { complaintsService } from '../services/complaintsService';
import { analyticsService } from '../services/analyticsService';
import KpiCard from '../components/dashboard/KpiCard';
import ComplaintsTrendChart from '../components/dashboard/ComplaintsTrendChart';
import SentimentDonutChart from '../components/dashboard/SentimentDonutChart';
import CategoryBarChart from '../components/dashboard/CategoryBarChart';
import CollectionBarChart from '../components/dashboard/CollectionBarChart';
import StatusPieChart from '../components/dashboard/StatusPieChart';
import RecentComplaintsTable from '../components/dashboard/RecentComplaintsTable';
import HighPriorityAlerts from '../components/dashboard/HighPriorityAlerts';
import AiInsightsCard from '../components/dashboard/AiInsightsCard';
import RecentActivityFeed from '../components/dashboard/RecentActivityFeed';
import ComplaintDrawer from '../components/complaints/ComplaintDrawer';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import {
  Inbox,
  Clock,
  CheckCircle2,
  AlertTriangle,
  TrendingUp,
  Timer
} from 'lucide-react';

export default function OverviewPage() {
  const { isDemoMode, refreshTrigger } = useApp();

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [complaints, setComplaints] = useState([]);
  const [selectedComplaint, setSelectedComplaint] = useState(null);

  const loadDashboardData = async (isBackground = false) => {
    if (!isBackground) setLoading(true);
    setError(null);
    try {
      const [analyticsRes, complaintsRes] = await Promise.all([
        analyticsService.getOverviewAnalytics('30d', isDemoMode),
        complaintsService.getComplaints({ limit: 20 }, isDemoMode),
      ]);
      setAnalytics(analyticsRes.data);
      setComplaints(complaintsRes.data);
    } catch (err) {
      if (!isBackground) {
        setError(err.message || 'Failed to load dashboard overview data.');
      }
    } finally {
      if (!isBackground) setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData(false);

    // Live background polling to automatically reflect complaints submitted from storefront
    const timer = setInterval(() => {
      loadDashboardData(true);
    }, 4000);

    return () => clearInterval(timer);
  }, [isDemoMode, refreshTrigger]);

  if (loading && !analytics) {
    return (
      <div className="py-24">
        <LoadingSpinner message="Assembling ResolveAI intelligence dashboard..." size="lg" />
      </div>
    );
  }

  if (error && !analytics) {
    return (
      <ErrorAlert
        title="Dashboard Offline"
        message={error}
        onRetry={loadDashboardData}
      />
    );
  }

  const kpis = analytics?.kpis || {};

  return (
    <div className="space-y-6">
      {/* Page Header / Welcome */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-1">
        <div>
          <h2 className="text-xl sm:text-2xl font-display font-bold text-forest">
            Executive Operations Overview
          </h2>
          <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
            Real-time complaint triage, NLP sentiment diagnostics, and resolution velocity.
          </p>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3.5 sm:gap-4">
        <KpiCard
          title="Total Inbound"
          value={kpis.totalComplaints || 142}
          change={kpis.prevWeekComparison?.totalChange || '+6.2%'}
          isPositiveChange={false}
          icon={Inbox}
          accentColor="berry"
        />
        <KpiCard
          title="Pending Cases"
          value={kpis.pendingComplaints || 28}
          change={kpis.prevWeekComparison?.pendingChange || '-12.5%'}
          isPositiveChange={true}
          icon={Clock}
          accentColor="amber"
        />
        <KpiCard
          title="Resolved Cases"
          value={kpis.resolvedComplaints || 114}
          change={kpis.prevWeekComparison?.resolvedChange || '+14.1%'}
          isPositiveChange={true}
          icon={CheckCircle2}
          accentColor="emerald"
        />
        <KpiCard
          title="High Priority"
          value={kpis.highPriorityComplaints || 19}
          change="neutral"
          icon={AlertTriangle}
          accentColor="rose"
        />
        <KpiCard
          title="Resolution Rate"
          value={`${kpis.resolutionRate || 80.3}%`}
          change={kpis.prevWeekComparison?.resolutionRateChange || '+3.4%'}
          isPositiveChange={true}
          icon={TrendingUp}
          accentColor="emerald"
        />
        <KpiCard
          title="Avg Resolution"
          value={`${kpis.avgResolutionTimeHours || 4.8}h`}
          change={kpis.prevWeekComparison?.avgTimeChange || '-1.2 hrs'}
          isPositiveChange={true}
          icon={Timer}
          accentColor="forest"
        />
      </div>

      {/* Primary Analytics Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ComplaintsTrendChart data={analytics?.volumeTrends || []} />
        </div>
        <div>
          <SentimentDonutChart data={analytics?.sentimentDistribution || []} />
        </div>
      </div>

      {/* Secondary Distribution Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <CategoryBarChart data={analytics?.categoryDistribution || []} />
        <CollectionBarChart data={analytics?.collectionDistribution || []} />
        <StatusPieChart data={analytics?.statusDistribution || []} />
      </div>

      {/* AI Insights and Urgent Triage Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <AiInsightsCard />
        </div>
        <div>
          <HighPriorityAlerts
            complaints={complaints}
            onSelectComplaint={(c) => setSelectedComplaint(c)}
          />
        </div>
      </div>

      {/* Recent Complaints Table & Activity Feed */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <RecentComplaintsTable
            complaints={complaints}
            onSelectComplaint={(c) => setSelectedComplaint(c)}
          />
        </div>
        <div>
          <RecentActivityFeed />
        </div>
      </div>

      {/* Interactive Complaint Drawer */}
      {selectedComplaint && (
        <ComplaintDrawer
          complaint={selectedComplaint}
          onClose={() => setSelectedComplaint(null)}
          onUpdated={() => loadDashboardData()}
        />
      )}
    </div>
  );
}
