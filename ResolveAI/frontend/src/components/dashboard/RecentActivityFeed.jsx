import React from 'react';
import { Activity, CheckCircle2, AlertTriangle, MessageSquare, ArrowRight } from 'lucide-react';

const ACTIVITIES = [
  {
    id: 'act-0',
    user: 'Alex Morgan',
    action: 'initiated KNN/CBR triage on cracked base lamp defect for',
    target: 'CMP00124',
    time: '8m ago',
    type: 'note'
  },
  {
    id: 'act-1',
    user: 'Alex Morgan',
    action: 're-routed courier shipment & refunded $15 shipping fee on',
    target: 'CMP-2026-8801',
    time: '24m ago',
    type: 'resolve'
  },
  {
    id: 'act-2',
    user: 'Carlos Ruiz',
    action: 'closed resolved ceramic dinnerware dispute for',
    target: 'CMP-2026-8804',
    time: '1h ago',
    type: 'resolve'
  },
  {
    id: 'act-3',
    user: 'System Bot',
    action: 'flagged SLA breach probability for duplicate payment ticket',
    target: 'CMP-2026-8802',
    time: '2h ago',
    type: 'alert'
  },
  {
    id: 'act-4',
    user: 'Sarah Jenkins',
    action: 'attached warehouse inspection photos to',
    target: 'CMP-2026-8803',
    time: '3h ago',
    type: 'note'
  }
];

export default function RecentActivityFeed() {
  return (
    <div className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle flex flex-col h-full">
      <div className="flex items-center space-x-2 mb-4">
        <Activity className="w-4 h-4 text-forest" />
        <h3 className="font-display font-bold text-sm text-forest">
          Audit & Resolution Feed
        </h3>
      </div>

      <div className="space-y-4 flex-1 overflow-y-auto">
        {ACTIVITIES.map((act) => (
          <div key={act.id} className="flex items-start space-x-3 text-xs">
            <div className="mt-0.5 shrink-0">
              {act.type === 'resolve' ? (
                <div className="w-5 h-5 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center">
                  <CheckCircle2 className="w-3 h-3" />
                </div>
              ) : act.type === 'alert' ? (
                <div className="w-5 h-5 rounded-full bg-rose-100 text-rose-600 flex items-center justify-center">
                  <AlertTriangle className="w-3 h-3" />
                </div>
              ) : (
                <div className="w-5 h-5 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center">
                  <MessageSquare className="w-3 h-3" />
                </div>
              )}
            </div>

            <div className="flex-1 min-w-0">
              <p className="text-gray-700 leading-snug">
                <strong className="text-forest">{act.user}</strong> {act.action}{' '}
                <span className="font-mono font-bold text-berry">{act.target}</span>
              </p>
              <span className="text-[10px] text-gray-400 block mt-0.5">{act.time}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
