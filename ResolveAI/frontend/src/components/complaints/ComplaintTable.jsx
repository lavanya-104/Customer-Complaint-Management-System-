import React from 'react';
import {
  ChevronUp,
  ChevronDown,
  ChevronsUpDown,
  Eye,
  ChevronLeft,
  ChevronRight,
  ArrowUpDown
} from 'lucide-react';
import { STATUS_COLORS, PRIORITY_COLORS, SENTIMENT_COLORS } from '../../utils/constants';
import { formatDate, formatTimeAgo } from '../../utils/formatters';
import LoadingSpinner from '../common/LoadingSpinner';
import EmptyState from '../common/EmptyState';

export default function ComplaintTable({
  complaints,
  isLoading,
  sortBy,
  sortOrder,
  onSort,
  page,
  limit,
  total,
  onPageChange,
  onSelectComplaint,
}) {
  const totalPages = Math.ceil(total / limit) || 1;

  const renderSortIcon = (field) => {
    if (sortBy !== field) {
      return <ChevronsUpDown className="w-3.5 h-3.5 text-gray-300 ml-1 inline" />;
    }
    return sortOrder === 'asc' ? (
      <ChevronUp className="w-3.5 h-3.5 text-berry ml-1 inline" />
    ) : (
      <ChevronDown className="w-3.5 h-3.5 text-berry ml-1 inline" />
    );
  };

  if (isLoading) {
    return (
      <div className="bg-white rounded-2xl border border-lavender p-12">
        <LoadingSpinner message="Querying complaints dataset..." />
      </div>
    );
  }

  if (!complaints || complaints.length === 0) {
    return (
      <EmptyState
        title="No complaints found"
        description="Try adjusting your search criteria or resetting active filters."
      />
    );
  }

  return (
    <div className="bg-white rounded-2xl border border-lavender/60 shadow-subtle overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-bg-subtle text-gray-500 font-semibold border-b border-lavender/60 select-none">
            <tr>
              <th
                onClick={() => onSort('id')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Complaint ID {renderSortIcon('id')}
              </th>
              <th
                onClick={() => onSort('customerName')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Customer {renderSortIcon('customerName')}
              </th>
              <th
                onClick={() => onSort('productName')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Product / Collection {renderSortIcon('productName')}
              </th>
              <th
                onClick={() => onSort('category')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Category {renderSortIcon('category')}
              </th>
              <th
                onClick={() => onSort('sentiment')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Sentiment {renderSortIcon('sentiment')}
              </th>
              <th
                onClick={() => onSort('priority')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Priority {renderSortIcon('priority')}
              </th>
              <th
                onClick={() => onSort('status')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Status {renderSortIcon('status')}
              </th>
              <th
                onClick={() => onSort('createdTimestamp')}
                className="py-3.5 px-4 cursor-pointer hover:text-forest"
              >
                Logged {renderSortIcon('createdTimestamp')}
              </th>
              <th className="py-3.5 px-4 text-right">Action</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-lavender/40 text-gray-800">
            {complaints.map((c) => {
              const statusStyle = STATUS_COLORS[c.status] || STATUS_COLORS.Open;
              const priorityStyle = PRIORITY_COLORS[c.priority] || PRIORITY_COLORS.Medium;
              const sentimentStyle = SENTIMENT_COLORS[c.sentiment] || SENTIMENT_COLORS.Neutral;

              return (
                <tr
                  key={c.id}
                  onClick={() => onSelectComplaint(c)}
                  className="hover:bg-bg-subtle/70 transition-colors cursor-pointer group"
                >
                  <td className="py-3.5 px-4 font-mono font-bold text-forest group-hover:text-berry">
                    {c.id}
                  </td>
                  <td className="py-3.5 px-4">
                    <div className="font-semibold text-gray-900">{c.customerName}</div>
                    <div className="text-[11px] text-gray-400 truncate max-w-[200px]">{c.customerEmail}</div>
                  </td>
                  <td className="py-3.5 px-4">
                    <div className="font-semibold text-gray-900 truncate max-w-[190px]">
                      {c.productName || c.product_name || 'Home & Living'}
                    </div>
                    <div className="text-[11px] font-medium text-berry">
                      {c.collection || c.product_category || 'Living Room'}
                    </div>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className="px-2 py-0.5 rounded-lg bg-gray-100 text-gray-700 font-medium">
                      {c.category}
                    </span>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className={`inline-flex items-center space-x-1.5 text-[11px] font-medium ${sentimentStyle.text}`}>
                      <span className="w-2 h-2 rounded-full" style={{ backgroundColor: sentimentStyle.color }} />
                      <span>{c.sentiment}</span>
                    </span>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-md border ${priorityStyle.bg} ${priorityStyle.text} ${priorityStyle.border}`}>
                      {c.priority}
                    </span>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className={`inline-flex items-center space-x-1.5 text-[11px] font-semibold px-2 py-0.5 rounded-full border ${statusStyle.bg} ${statusStyle.text} ${statusStyle.border}`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${statusStyle.dot}`} />
                      <span>{c.status}</span>
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-gray-500 font-medium">
                    {formatTimeAgo(c.createdTimestamp)}
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectComplaint(c);
                      }}
                      className="p-1.5 rounded-lg text-gray-400 hover:text-berry hover:bg-berry-50 transition-colors"
                      title="Inspect Complaint"
                    >
                      <Eye className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      <div className="p-4 border-t border-lavender/60 bg-bg-subtle/50 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-gray-600">
        <div>
          Showing page <span className="font-bold text-gray-900">{page}</span> of{' '}
          <span className="font-bold text-gray-900">{totalPages}</span> ({total} total items)
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => onPageChange(page - 1)}
            disabled={page <= 1}
            className="p-1.5 rounded-lg border border-lavender bg-white hover:bg-bg-subtle disabled:opacity-40 disabled:cursor-not-allowed text-gray-700"
            aria-label="Previous Page"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>

          <span className="px-3 py-1 font-semibold text-forest bg-white rounded-lg border border-lavender">
            {page}
          </span>

          <button
            onClick={() => onPageChange(page + 1)}
            disabled={page >= totalPages}
            className="p-1.5 rounded-lg border border-lavender bg-white hover:bg-bg-subtle disabled:opacity-40 disabled:cursor-not-allowed text-gray-700"
            aria-label="Next Page"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
