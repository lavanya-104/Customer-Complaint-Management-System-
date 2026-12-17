import React from 'react';
import { X, Mail, Phone, MapPin, Calendar, ShoppingBag, ShieldCheck, Clock, ExternalLink } from 'lucide-react';
import Button from '../common/Button';
import { formatDate, formatTimeAgo } from '../../utils/formatters';
import { STATUS_COLORS, PRIORITY_COLORS } from '../../utils/constants';

export default function CustomerDrawer({ customer, complaints = [], onClose, onSelectComplaint }) {
  if (!customer) return null;

  const customerComplaints = complaints.filter(c => c.customerId === customer.id);

  return (
    <div className="fixed inset-0 z-50 overflow-hidden bg-black/50 backdrop-blur-xs flex justify-end animate-in fade-in duration-200">
      <div className="w-full max-w-xl bg-white h-full shadow-2xl border-l border-lavender flex flex-col transform transition-transform duration-300">
        {/* Header */}
        <div className="p-5 border-b border-lavender/70 bg-bg-subtle/50 flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 rounded-2xl bg-forest text-white font-display font-bold text-base flex items-center justify-center shadow-sm">
              {customer.name.split(' ').map(n => n[0]).join('')}
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="font-display font-bold text-base text-forest">{customer.name}</h3>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-berry-50 text-berry border border-berry-200">
                  {customer.tier}
                </span>
              </div>
              <p className="text-xs text-gray-500 font-mono mt-0.5">{customer.id} &bull; Member since {formatDate(customer.memberSince)}</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-xl text-gray-400 hover:text-forest hover:bg-lavender-light transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-5 space-y-5">
          {/* Contact Details Grid */}
          <div className="grid grid-cols-2 gap-3 p-4 rounded-2xl bg-bg-subtle/80 border border-lavender/60 text-xs">
            <div className="flex items-center space-x-2">
              <Mail className="w-4 h-4 text-gray-400 shrink-0" />
              <span className="text-gray-700 truncate">{customer.email}</span>
            </div>
            <div className="flex items-center space-x-2">
              <Phone className="w-4 h-4 text-gray-400 shrink-0" />
              <span className="text-gray-700">{customer.phone}</span>
            </div>
            <div className="flex items-center space-x-2">
              <MapPin className="w-4 h-4 text-gray-400 shrink-0" />
              <span className="text-gray-700">{customer.location}</span>
            </div>
            <div className="flex items-center space-x-2">
              <ShoppingBag className="w-4 h-4 text-gray-400 shrink-0" />
              <span className="text-gray-700 font-medium">{customer.lifetimeOrders} Lifetime Orders ({customer.totalSpent})</span>
            </div>
          </div>

          {/* Associated GoodSpace Collections */}
          {customer.preferredCollections && (
            <div className="p-3.5 rounded-2xl bg-white border border-lavender/60 text-xs shadow-subtle">
              <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 block mb-1.5">
                Associated GoodSpace Collections
              </span>
              <div className="flex flex-wrap gap-1.5">
                {customer.preferredCollections.map((col) => (
                  <span
                    key={col}
                    className="text-xs font-semibold px-2.5 py-1 rounded-xl bg-berry-50 text-berry border border-berry-200"
                  >
                    {col}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Account Notes */}
          {customer.notes && (
            <div className="p-3.5 rounded-2xl bg-white border border-lavender/60 text-xs shadow-subtle">
              <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 block mb-1">
                Account Experience Notes
              </span>
              <p className="text-gray-700 leading-relaxed italic">{customer.notes}</p>
            </div>
          )}

          {/* Complaint History */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-forest">
                Complaint History ({customerComplaints.length})
              </span>
              <span className="text-[11px] text-gray-500">
                Resolution rate: {customer.totalComplaints ? Math.round((customer.resolvedComplaints / customer.totalComplaints) * 100) : 100}%
              </span>
            </div>

            {customerComplaints.length === 0 ? (
              <div className="p-6 text-center text-xs text-gray-400 bg-bg-subtle rounded-xl">
                No active complaints filed by this customer.
              </div>
            ) : (
              customerComplaints.map((c) => {
                const sStyle = STATUS_COLORS[c.status] || STATUS_COLORS.Open;
                const pStyle = PRIORITY_COLORS[c.priority] || PRIORITY_COLORS.Medium;

                return (
                  <div
                    key={c.id}
                    onClick={() => onSelectComplaint && onSelectComplaint(c)}
                    className="p-3.5 rounded-xl bg-white border border-lavender/60 shadow-subtle hover:border-berry transition-all cursor-pointer group"
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <div className="flex items-center space-x-2">
                        <span className="font-mono text-xs font-bold text-forest group-hover:text-berry">
                          {c.id}
                        </span>
                        <span className="text-[11px] font-semibold text-gray-600">
                          {c.category}
                        </span>
                        {(c.productName || c.product_name) && (
                          <span className="text-[10px] font-medium text-berry">
                            &bull; {c.productName || c.product_name} ({c.collection || c.product_category || 'General'})
                          </span>
                        )}
                      </div>

                      <div className="flex items-center space-x-1.5">
                        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${sStyle.bg} ${sStyle.text} ${sStyle.border}`}>
                          {c.status}
                        </span>
                        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-md border ${pStyle.bg} ${pStyle.text} ${pStyle.border}`}>
                          {c.priority}
                        </span>
                      </div>
                    </div>

                    <p className="text-xs text-gray-700 line-clamp-2 leading-relaxed">
                      "{c.complaintText}"
                    </p>

                    <div className="mt-2.5 pt-2 border-t border-lavender/40 flex items-center justify-between text-[11px] text-gray-400">
                      <span>Logged {formatTimeAgo(c.createdTimestamp)}</span>
                      <span className="text-berry font-semibold group-hover:underline flex items-center">
                        Open Ticket Details &rarr;
                      </span>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-lavender/70 bg-bg-subtle/50 flex justify-end">
          <Button variant="outline" size="sm" onClick={onClose}>
            Close Profile
          </Button>
        </div>
      </div>
    </div>
  );
}
