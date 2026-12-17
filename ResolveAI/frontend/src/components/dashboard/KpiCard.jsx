import React from 'react';
import { ArrowUpRight, ArrowDownRight, Minus } from 'lucide-react';

export default function KpiCard({
  title,
  value,
  subvalue,
  change,
  isPositiveChange,
  icon: Icon,
  accentColor = 'berry', // 'berry' | 'emerald' | 'amber' | 'rose' | 'forest'
}) {
  const accentBorderMap = {
    berry: 'border-l-4 border-l-berry hover:border-l-berry-accent',
    emerald: 'border-l-4 border-l-emerald-500 hover:border-l-emerald-600',
    amber: 'border-l-4 border-l-amber-500 hover:border-l-amber-600',
    rose: 'border-l-4 border-l-rose-500 hover:border-l-rose-600',
    forest: 'border-l-4 border-l-forest hover:border-l-forest-surface',
  };

  const iconBgMap = {
    berry: 'bg-berry-50 text-berry',
    emerald: 'bg-emerald-50 text-emerald-600',
    amber: 'bg-amber-50 text-amber-600',
    rose: 'bg-rose-50 text-rose-600',
    forest: 'bg-forest/10 text-forest',
  };

  return (
    <div
      className={`bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle hover:shadow-card transition-all duration-200 ${accentBorderMap[accentColor] || accentBorderMap.berry}`}
    >
      <div className="flex items-start justify-between">
        <div>
          <span className="text-[11px] font-semibold uppercase tracking-wider text-gray-500 block">
            {title}
          </span>
          <div className="flex items-baseline space-x-2 mt-1.5">
            <span className="text-2xl sm:text-3xl font-display font-bold text-gray-900 tracking-tight">
              {value}
            </span>
            {subvalue && (
              <span className="text-xs text-gray-400 font-medium">{subvalue}</span>
            )}
          </div>
        </div>

        {Icon && (
          <div className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${iconBgMap[accentColor]}`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>

      {change && (
        <div className="mt-3 pt-3 border-t border-lavender/40 flex items-center justify-between text-xs">
          <div className="flex items-center space-x-1">
            {isPositiveChange ? (
              <span className="text-emerald-600 font-semibold flex items-center">
                <ArrowUpRight className="w-3.5 h-3.5 mr-0.5" />
                {change}
              </span>
            ) : change === 'neutral' ? (
              <span className="text-gray-500 font-medium flex items-center">
                <Minus className="w-3 h-3 mr-0.5" /> Same as last week
              </span>
            ) : (
              <span className="text-rose-600 font-semibold flex items-center">
                <ArrowDownRight className="w-3.5 h-3.5 mr-0.5" />
                {change}
              </span>
            )}
            <span className="text-gray-400 text-[11px]">vs last period</span>
          </div>
        </div>
      )}
    </div>
  );
}
