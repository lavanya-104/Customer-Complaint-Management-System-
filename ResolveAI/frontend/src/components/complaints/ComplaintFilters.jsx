import React from 'react';
import { Search, Filter, RotateCcw, Download } from 'lucide-react';
import {
  COMPLAINT_CATEGORIES,
  GOODSPACE_COLLECTIONS,
  COMPLAINT_STATUSES,
  COMPLAINT_PRIORITIES,
  SENTIMENTS
} from '../../utils/constants';
import Button from '../common/Button';

export default function ComplaintFilters({
  filters,
  onFilterChange,
  onResetFilters,
  onExportCsv,
  totalResults = 0,
}) {
  return (
    <div className="bg-white rounded-2xl p-4 sm:p-5 border border-lavender/60 shadow-subtle space-y-4">
      {/* Top Search & Actions Row */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
        {/* Search Bar */}
        <div className="relative flex-1 max-w-lg">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            placeholder="Search by ID, customer name, email, product, or collection..."
            value={filters.search}
            onChange={(e) => onFilterChange('search', e.target.value)}
            className="w-full pl-9 pr-4 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 text-gray-900"
          />
        </div>

        {/* Action buttons */}
        <div className="flex items-center space-x-2 shrink-0">
          <Button
            variant="outline"
            size="sm"
            icon={RotateCcw}
            onClick={onResetFilters}
            className="text-gray-600 hover:text-forest"
          >
            Reset
          </Button>

          {onExportCsv && (
            <Button
              variant="outline"
              size="sm"
              icon={Download}
              onClick={onExportCsv}
              className="text-gray-700"
            >
              Export CSV
            </Button>
          )}
        </div>
      </div>

      {/* Filter Selectors Row */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5 pt-3 border-t border-lavender/40 text-xs">
        {/* Collection */}
        <div>
          <label className="block text-[11px] font-semibold text-gray-500 mb-1">
            Collection
          </label>
          <select
            value={filters.collection || 'All'}
            onChange={(e) => onFilterChange('collection', e.target.value)}
            className="w-full px-2.5 py-1.5 rounded-xl bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-xs text-gray-800"
          >
            <option value="All">All Collections</option>
            {GOODSPACE_COLLECTIONS.map(c => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>

        {/* Category */}
        <div>
          <label className="block text-[11px] font-semibold text-gray-500 mb-1">
            Category
          </label>
          <select
            value={filters.category}
            onChange={(e) => onFilterChange('category', e.target.value)}
            className="w-full px-2.5 py-1.5 rounded-xl bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-xs text-gray-800"
          >
            <option value="All">All Categories</option>
            {COMPLAINT_CATEGORIES.map(c => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>

        {/* Status */}
        <div>
          <label className="block text-[11px] font-semibold text-gray-500 mb-1">
            Status
          </label>
          <select
            value={filters.status}
            onChange={(e) => onFilterChange('status', e.target.value)}
            className="w-full px-2.5 py-1.5 rounded-xl bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-xs text-gray-800"
          >
            <option value="All">All Statuses</option>
            {COMPLAINT_STATUSES.map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>

        {/* Priority */}
        <div>
          <label className="block text-[11px] font-semibold text-gray-500 mb-1">
            Priority
          </label>
          <select
            value={filters.priority}
            onChange={(e) => onFilterChange('priority', e.target.value)}
            className="w-full px-2.5 py-1.5 rounded-xl bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-xs text-gray-800"
          >
            <option value="All">All Priorities</option>
            {COMPLAINT_PRIORITIES.map(p => (
              <option key={p} value={p}>{p}</option>
            ))}
          </select>
        </div>

        {/* Sentiment */}
        <div>
          <label className="block text-[11px] font-semibold text-gray-500 mb-1">
            Sentiment
          </label>
          <select
            value={filters.sentiment}
            onChange={(e) => onFilterChange('sentiment', e.target.value)}
            className="w-full px-2.5 py-1.5 rounded-xl bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-xs text-gray-800"
          >
            <option value="All">All Sentiments</option>
            {SENTIMENTS.map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>

        {/* Results Count Badge */}
        <div className="flex items-end justify-start lg:justify-end pb-1">
          <span className="text-[11px] text-gray-500">
            Showing <strong className="text-forest font-semibold">{totalResults}</strong> cases
          </span>
        </div>
      </div>
    </div>
  );
}
