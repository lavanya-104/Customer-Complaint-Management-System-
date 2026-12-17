import React from 'react';
import { AlertTriangle, Clock, ArrowRight } from 'lucide-react';
import { formatTimeAgo } from '../../utils/formatters';
import { PRIORITY_COLORS, STATUS_COLORS } from '../../utils/constants';

export default function HighPriorityAlerts({ complaints, onSelectComplaint }) {
  const highPriorityCases = complaints
    .filter(c => (c.priority === 'Urgent' || c.priority === 'High') && c.status !== 'Resolved' && c.status !== 'Closed')
    .slice(0, 4);

  return (
    <div className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle flex flex-col h-full">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <div className="w-7 h-7 rounded-lg bg-rose-100 text-rose-600 flex items-center justify-center">
            <AlertTriangle className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-display font-bold text-sm text-forest">
              Urgent & High Priority Cases
            </h3>
            <p className="text-[11px] text-gray-400">
              Requiring SLA-compliant triage response
            </p>
          </div>
        </div>

        <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200">
          {highPriorityCases.length} Active
        </span>
      </div>

      <div className="space-y-2.5 flex-1 overflow-y-auto">
        {highPriorityCases.length === 0 ? (
          <div className="p-6 text-center text-xs text-gray-400">
            No urgent SLA violations currently pending.
          </div>
        ) : (
          highPriorityCases.map((c) => {
            const pStyle = PRIORITY_COLORS[c.priority] || PRIORITY_COLORS.High;
            const sStyle = STATUS_COLORS[c.status] || STATUS_COLORS.Open;

            return (
              <div
                key={c.id}
                onClick={() => onSelectComplaint && onSelectComplaint(c)}
                className="p-3 rounded-xl bg-bg-subtle/70 hover:bg-white hover:shadow-subtle border border-lavender/60 transition-all cursor-pointer group"
              >
                <div className="flex items-center justify-between mb-1.5">
                  <div className="flex items-center space-x-2">
                    <span className="font-mono text-xs font-bold text-forest group-hover:text-berry transition-colors">
                      {c.id}
                    </span>
                    <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border ${pStyle.bg} ${pStyle.text} ${pStyle.border}`}>
                      {c.priority}
                    </span>
                  </div>

                  <span className="text-[10px] text-gray-400 flex items-center">
                    <Clock className="w-3 h-3 mr-1" />
                    {formatTimeAgo(c.createdTimestamp)}
                  </span>
                </div>

                <div className="flex items-center space-x-1.5 text-[11px] text-berry font-semibold mb-1">
                  <span>{c.productName || c.product_name || 'Home & Living SKU'}</span>
                  <span className="text-gray-300">&bull;</span>
                  <span className="text-gray-500 font-normal">{c.collection || c.product_category || 'Living Room'}</span>
                </div>

                <p className="text-xs text-gray-700 font-medium line-clamp-2">
                  <strong className="text-forest font-semibold">{c.customerName}:</strong> "{c.complaintText}"
                </p>

                <div className="mt-2 flex items-center justify-between text-[11px] pt-1.5 border-t border-lavender/40">
                  <span className="text-gray-500 font-medium">{c.category}</span>
                  <div className="flex items-center space-x-1 text-berry group-hover:translate-x-0.5 transition-transform font-semibold text-[11px]">
                    <span>Review Case</span>
                    <ArrowRight className="w-3 h-3" />
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
