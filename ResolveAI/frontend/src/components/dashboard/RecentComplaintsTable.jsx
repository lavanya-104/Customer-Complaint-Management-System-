import React from 'react';
import { Link } from 'react-router-dom';
import { ChevronRight, ExternalLink } from 'lucide-react';
import { formatTimeAgo } from '../../utils/formatters';
import { STATUS_COLORS, PRIORITY_COLORS, SENTIMENT_COLORS } from '../../utils/constants';

export default function RecentComplaintsTable({ complaints, onSelectComplaint }) {
  const recentItems = complaints.slice(0, 6);

  return (
    <div className="bg-white rounded-2xl border border-lavender/60 shadow-subtle overflow-hidden">
      <div className="p-5 border-b border-lavender/60 flex items-center justify-between">
        <div>
          <h3 className="font-display font-bold text-base text-forest">
            Recent Inbound Complaints
          </h3>
          <p className="text-xs text-gray-400 mt-0.5">
            Latest customer submissions across GoodSpace channels
          </p>
        </div>

        <Link
          to="/complaints"
          className="inline-flex items-center space-x-1 text-xs font-semibold text-berry hover:text-berry-700 transition-colors"
        >
          <span>View All Complaints</span>
          <ChevronRight className="w-4 h-4" />
        </Link>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-bg-subtle text-gray-500 font-semibold border-b border-lavender/60">
            <tr>
              <th className="py-3 px-4">Complaint ID</th>
              <th className="py-3 px-4">Customer</th>
              <th className="py-3 px-4">Category</th>
              <th className="py-3 px-4">Sentiment</th>
              <th className="py-3 px-4">Priority</th>
              <th className="py-3 px-4">Status</th>
              <th className="py-3 px-4 text-right">Received</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-lavender/40 text-gray-800">
            {recentItems.map((c) => {
              const statusStyle = STATUS_COLORS[c.status] || STATUS_COLORS.Open;
              const priorityStyle = PRIORITY_COLORS[c.priority] || PRIORITY_COLORS.Medium;
              const sentimentStyle = SENTIMENT_COLORS[c.sentiment] || SENTIMENT_COLORS.Neutral;

              return (
                <tr
                  key={c.id}
                  onClick={() => onSelectComplaint && onSelectComplaint(c)}
                  className="hover:bg-bg-subtle/70 transition-colors cursor-pointer group"
                >
                  <td className="py-3.5 px-4 font-mono font-bold text-forest group-hover:text-berry">
                    {c.id}
                  </td>
                  <td className="py-3.5 px-4">
                    <div className="font-semibold text-gray-900">{c.customerName || c.customer_name}</div>
                    <div className="text-[11px] text-berry font-medium truncate max-w-[220px]">
                      {c.productName || c.product_name || 'Home & Living'} &bull; {c.collection || c.product_category || 'Living Room'}
                    </div>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className="px-2 py-0.5 rounded-lg bg-gray-100 text-gray-700 font-medium">
                      {c.category}
                    </span>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className={`inline-flex items-center space-x-1 text-[11px] font-medium ${sentimentStyle.text}`}>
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
                  <td className="py-3.5 px-4 text-right text-gray-400 font-medium">
                    {formatTimeAgo(c.createdTimestamp)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
