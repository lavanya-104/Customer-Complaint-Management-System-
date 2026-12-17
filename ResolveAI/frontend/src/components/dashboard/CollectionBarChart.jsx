import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell
} from 'recharts';
import { Layers } from 'lucide-react';

export default function CollectionBarChart({ data }) {
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const item = payload[0].payload;
      return (
        <div className="bg-forest text-white p-2.5 rounded-xl shadow-xl text-xs border border-forest-border">
          <p className="font-semibold text-white">{item.collection}</p>
          <div className="space-y-0.5 mt-1 text-gray-300">
            <p>Total Cases: <span className="font-bold text-white">{item.count}</span> ({item.percentage}%)</p>
            <p>Resolved: <span className="text-emerald-400 font-bold">{item.resolved}</span></p>
            <p>Pending: <span className="text-amber-400 font-bold">{item.pending}</span></p>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle flex flex-col h-full">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <div className="w-7 h-7 rounded-lg bg-berry-50 text-berry flex items-center justify-center">
            <Layers className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-display font-bold text-base text-forest">
              Home & Living Collection Analysis
            </h3>
            <p className="text-xs text-gray-400 mt-0.5">
              Complaint distribution across GoodSpace's 5 core collections
            </p>
          </div>
        </div>
      </div>

      <div className="w-full h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            layout="vertical"
            margin={{ top: 5, right: 20, left: 25, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#EFEBF2" />
            <XAxis type="number" stroke="#9CA3AF" fontSize={11} tickLine={false} axisLine={false} />
            <YAxis
              type="category"
              dataKey="collection"
              stroke="#4B5563"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              width={110}
            />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="count" radius={[0, 8, 8, 0]} barSize={16}>
              {data?.map((entry, index) => (
                <Cell key={`coll-cell-${index}`} fill={entry.fill || '#A04668'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
