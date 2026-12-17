import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { analyticsService } from '../services/analyticsService';
import ComplaintsTrendChart from '../components/dashboard/ComplaintsTrendChart';
import SentimentDonutChart from '../components/dashboard/SentimentDonutChart';
import CategoryBarChart from '../components/dashboard/CategoryBarChart';
import CollectionBarChart from '../components/dashboard/CollectionBarChart';
import StatusPieChart from '../components/dashboard/StatusPieChart';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import Button from '../components/common/Button';
import { exportToCsv } from '../utils/exportCsv';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend
} from 'recharts';
import { Download, Calendar, TrendingUp, AlertTriangle, ShieldCheck, CheckCircle2 } from 'lucide-react';

export default function AnalyticsPage() {
  const { isDemoMode } = useApp();

  const [dateRange, setDateRange] = useState('30d');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadAnalytics = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await analyticsService.getOverviewAnalytics(dateRange, isDemoMode);
      setData(res.data);
    } catch (err) {
      setError(err.message || 'Failed to load analytics data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, [dateRange, isDemoMode]);

  const handleExportCsv = () => {
    if (data?.repeatPatterns) {
      exportToCsv('ResolveAI_Repeat_Patterns', data.repeatPatterns);
    }
  };

  if (loading && !data) {
    return (
      <div className="py-24">
        <LoadingSpinner message="Calculating SLA resolution metrics & trend analytics..." size="lg" />
      </div>
    );
  }

  if (error && !data) {
    return (
      <ErrorAlert
        title="Analytics Engine Error"
        message={error}
        onRetry={loadAnalytics}
      />
    );
  }

  return (
    <div className="space-y-6">
      {/* Header and Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-xl sm:text-2xl font-display font-bold text-forest">
            Resolution & Performance Analytics
          </h2>
          <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
            Holistic metrics tracking SLA compliance, recurring defect frequency, and resolution speed.
          </p>
        </div>

        {/* Date Filter & Export */}
        <div className="flex items-center space-x-2.5">
          <div className="inline-flex rounded-xl bg-white border border-lavender p-1 text-xs font-semibold shadow-subtle">
            {['7d', '30d', '90d', '1y'].map((range) => (
              <button
                key={range}
                onClick={() => setDateRange(range)}
                className={`px-3 py-1 rounded-lg uppercase tracking-wider text-[11px] transition-all ${
                  dateRange === range
                    ? 'bg-berry text-white shadow-xs'
                    : 'text-gray-600 hover:text-forest'
                }`}
              >
                {range}
              </button>
            ))}
          </div>

          <Button
            variant="outline"
            size="sm"
            icon={Download}
            onClick={handleExportCsv}
          >
            Export CSV
          </Button>
        </div>
      </div>

      {/* Main Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ComplaintsTrendChart data={data?.volumeTrends || []} />
        </div>
        <div>
          <SentimentDonutChart data={data?.sentimentDistribution || []} />
        </div>
      </div>

      {/* Resolution Performance vs SLA Target (Bar Chart) */}
      <div className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="font-display font-bold text-base text-forest">
              Mean Resolution Time vs Target SLA (Hours)
            </h3>
            <p className="text-xs text-gray-400 mt-0.5">
              Comparison of actual resolution time against target SLA threshold by category
            </p>
          </div>
        </div>

        <div className="w-full h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={data?.resolutionPerformance || []}
              margin={{ top: 10, right: 10, left: -10, bottom: 0 }}
            >
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#EFEBF2" />
              <XAxis dataKey="category" stroke="#6B7280" fontSize={11} tickLine={false} />
              <YAxis stroke="#6B7280" fontSize={11} tickLine={false} axisLine={false} unit="h" />
              <Tooltip
                content={({ active, payload, label }) => {
                  if (active && payload && payload.length) {
                    return (
                      <div className="bg-forest text-white p-2.5 rounded-xl text-xs border border-forest-border shadow-xl">
                        <p className="font-bold">{label}</p>
                        <p className="text-berry-200 mt-1">Actual: {payload[0]?.value} hrs</p>
                        <p className="text-gray-300">Target SLA: {payload[1]?.value} hrs</p>
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Legend />
              <Bar dataKey="avgHours" name="Actual Mean Time (Hours)" fill="#A04668" radius={[6, 6, 0, 0]} />
              <Bar dataKey="targetHours" name="Target SLA (Hours)" fill="#D9D0DE" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Categories, Collections & Lifecycle Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <CategoryBarChart data={data?.categoryDistribution || []} />
        <CollectionBarChart data={data?.collectionDistribution || []} />
        <StatusPieChart data={data?.statusDistribution || []} />
      </div>

      {/* Repeated Complaint Patterns Table */}
      <div className="bg-white rounded-2xl border border-lavender/60 shadow-subtle overflow-hidden">
        <div className="p-5 border-b border-lavender/60 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center">
              <AlertTriangle className="w-4 h-4" />
            </div>
            <div>
              <h3 className="font-display font-bold text-base text-forest">
                Repeated Complaint Patterns & Defect Clusters
              </h3>
              <p className="text-xs text-gray-400">
                Systemic friction points with high financial and customer retention impact
              </p>
            </div>
          </div>

          <span className="text-[11px] font-bold px-2.5 py-1 rounded-full bg-rose-50 text-rose-700 border border-rose-200">
            {data?.repeatPatterns?.length || 0} Critical Clusters
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-bg-subtle text-gray-500 font-semibold border-b border-lavender/60">
              <tr>
                <th className="py-3 px-4">Pattern / Defect Issue</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4 text-center">Incidents</th>
                <th className="py-3 px-4">Risk Severity</th>
                <th className="py-3 px-4 text-right">Impacted GMV</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-lavender/40 text-gray-800">
              {data?.repeatPatterns?.map((pat, idx) => {
                const severityStyle =
                  pat.riskLevel === 'Critical'
                    ? 'bg-rose-100 text-rose-800 border-rose-300'
                    : pat.riskLevel === 'High'
                    ? 'bg-orange-100 text-orange-800 border-orange-300'
                    : 'bg-amber-100 text-amber-800 border-amber-300';

                return (
                  <tr key={idx} className="hover:bg-bg-subtle/70 transition-colors">
                    <td className="py-3.5 px-4 font-semibold text-gray-900">
                      {pat.issue}
                    </td>
                    <td className="py-3.5 px-4 text-gray-600">
                      <span className="px-2 py-0.5 rounded-md bg-gray-100 font-medium">
                        {pat.category}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-center font-bold text-gray-900 font-mono">
                      {pat.occurrences}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${severityStyle}`}>
                        {pat.riskLevel}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono font-bold text-forest">
                      {pat.impactedRevenue}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
