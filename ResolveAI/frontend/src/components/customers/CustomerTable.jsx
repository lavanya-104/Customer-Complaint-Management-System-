import React from 'react';
import { Mail, Phone, MapPin, AlertCircle, CheckCircle, ShieldAlert, ChevronRight, User } from 'lucide-react';

export default function CustomerTable({ customers, onSelectCustomer }) {
  return (
    <div className="bg-white rounded-2xl border border-lavender/60 shadow-subtle overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-bg-subtle text-gray-500 font-semibold border-b border-lavender/60">
            <tr>
              <th className="py-3.5 px-4">Customer</th>
              <th className="py-3.5 px-4">Location</th>
              <th className="py-3.5 px-4">Account Tier</th>
              <th className="py-3.5 px-4">Collections</th>
              <th className="py-3.5 px-4">Orders</th>
              <th className="py-3.5 px-4">Lifetime Spend</th>
              <th className="py-3.5 px-4">Complaints</th>
              <th className="py-3.5 px-4">Sentiment Trend</th>
              <th className="py-3.5 px-4 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-lavender/40 text-gray-800">
            {customers.map((c) => {
              const tierBadge =
                c.tier === 'VIP'
                  ? 'bg-berry-50 text-berry border-berry-200'
                  : c.tier === 'Loyalty Gold'
                  ? 'bg-amber-50 text-amber-700 border-amber-200'
                  : 'bg-gray-100 text-gray-600 border-gray-200';

              const sentimentBadge =
                c.sentimentTrend === 'Positive'
                  ? 'text-emerald-600 bg-emerald-50 border-emerald-200'
                  : c.sentimentTrend === 'Negative'
                  ? 'text-rose-600 bg-rose-50 border-rose-200'
                  : 'text-gray-600 bg-gray-50 border-gray-200';

              return (
                <tr
                  key={c.id}
                  onClick={() => onSelectCustomer(c)}
                  className="hover:bg-bg-subtle/70 transition-colors cursor-pointer group"
                >
                  <td className="py-3.5 px-4">
                    <div className="flex items-center space-x-3">
                      <div className="w-8 h-8 rounded-xl bg-forest text-white font-bold flex items-center justify-center shrink-0 text-xs">
                        {c.name.split(' ').map(n => n[0]).join('')}
                      </div>
                      <div>
                        <div className="font-semibold text-gray-900 group-hover:text-berry transition-colors">
                          {c.name}
                        </div>
                        <div className="text-[11px] text-gray-400 font-mono">{c.id} &bull; {c.email}</div>
                      </div>
                    </div>
                  </td>

                  <td className="py-3.5 px-4 text-gray-600">
                    <div className="flex items-center space-x-1">
                      <MapPin className="w-3 h-3 text-gray-400" />
                      <span>{c.location}</span>
                    </div>
                  </td>

                  <td className="py-3.5 px-4">
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${tierBadge}`}>
                      {c.tier}
                    </span>
                  </td>

                  <td className="py-3.5 px-4">
                    <div className="flex flex-wrap gap-1 max-w-[150px]">
                      {c.preferredCollections?.map((col) => (
                        <span key={col} className="text-[10px] font-medium px-1.5 py-0.5 rounded bg-bg-subtle text-forest border border-lavender/60">
                          {col}
                        </span>
                      )) || <span className="text-gray-400 text-[10px]">Home & Living</span>}
                    </div>
                  </td>

                  <td className="py-3.5 px-4 font-semibold text-gray-700">
                    {c.lifetimeOrders}
                  </td>

                  <td className="py-3.5 px-4 font-bold text-gray-900 font-mono">
                    {c.totalSpent}
                  </td>

                  <td className="py-3.5 px-4">
                    <div className="flex items-center space-x-1.5">
                      <span className="font-bold text-gray-900">{c.totalComplaints}</span>
                      <span className="text-[10px] text-gray-400">
                        ({c.resolvedComplaints} res / {c.pendingComplaints} pend)
                      </span>
                    </div>
                  </td>

                  <td className="py-3.5 px-4">
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-md border ${sentimentBadge}`}>
                      {c.sentimentTrend}
                    </span>
                  </td>

                  <td className="py-3.5 px-4 text-right">
                    <div className="inline-flex items-center text-gray-400 group-hover:text-berry text-xs font-semibold">
                      <span>View</span>
                      <ChevronRight className="w-4 h-4 ml-0.5" />
                    </div>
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
