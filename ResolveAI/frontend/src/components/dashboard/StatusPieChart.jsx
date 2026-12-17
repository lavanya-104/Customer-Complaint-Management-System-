import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';

export default function StatusPieChart({ data }) {
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const item = payload[0].payload;
      return (
        <div className="bg-forest text-white p-2.5 rounded-xl shadow-xl text-xs border border-forest-border">
          <p className="font-semibold text-white">{item.name}</p>
          <p className="text-gray-300 mt-0.5">{item.value} complaints</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle flex flex-col h-full">
      <div className="mb-2">
        <h3 className="font-display font-bold text-base text-forest">
          Lifecycle Status Breakdown
        </h3>
        <p className="text-xs text-gray-400 mt-0.5">
          Resolution pipeline from intake to closed
        </p>
      </div>

      <div className="w-full h-56 relative flex items-center justify-center">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Tooltip content={<CustomTooltip />} />
            <Pie
              data={data}
              innerRadius={50}
              outerRadius={75}
              paddingAngle={3}
              dataKey="value"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.fill} stroke="none" />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div className="flex flex-wrap items-center justify-center gap-2 pt-2 border-t border-lavender/40">
        {data.map((item) => (
          <span
            key={item.name}
            className="inline-flex items-center space-x-1.5 text-xs text-gray-600 px-2 py-0.5 rounded-lg bg-bg-subtle"
          >
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: item.fill }} />
            <span className="font-medium">{item.name}:</span>
            <span className="font-bold text-gray-900">{item.value}</span>
          </span>
        ))}
      </div>
    </div>
  );
}
