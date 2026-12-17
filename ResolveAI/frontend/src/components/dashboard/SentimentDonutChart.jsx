import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';

export default function SentimentDonutChart({ data }) {
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const item = payload[0].payload;
      return (
        <div className="bg-forest text-white p-2.5 rounded-xl shadow-xl text-xs border border-forest-border">
          <p className="font-semibold text-white">{item.name} Sentiment</p>
          <p className="text-gray-300 mt-0.5">
            {item.value} complaints ({item.percentage}%)
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle flex flex-col h-full">
      <div className="mb-2">
        <h3 className="font-display font-bold text-base text-forest">
          Customer Sentiment Distribution
        </h3>
        <p className="text-xs text-gray-400 mt-0.5">
          Sentiment classified across open & resolved tickets
        </p>
      </div>

      <div className="w-full h-56 relative flex items-center justify-center">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Tooltip content={<CustomTooltip />} />
            <Pie
              data={data}
              innerRadius={55}
              outerRadius={80}
              paddingAngle={4}
              dataKey="value"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
          <span className="text-xs font-semibold text-gray-400">Total</span>
          <span className="text-xl font-display font-bold text-gray-900">
            {data.reduce((acc, curr) => acc + curr.value, 0)}
          </span>
        </div>
      </div>

      {/* Legend */}
      <div className="grid grid-cols-3 gap-2 pt-2 border-t border-lavender/40 text-center">
        {data.map((item) => (
          <div key={item.name} className="flex flex-col items-center">
            <div className="flex items-center space-x-1.5 text-xs text-gray-600">
              <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: item.color }} />
              <span className="font-medium">{item.name}</span>
            </div>
            <span className="text-sm font-bold text-gray-900 mt-0.5">
              {item.percentage}%
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
