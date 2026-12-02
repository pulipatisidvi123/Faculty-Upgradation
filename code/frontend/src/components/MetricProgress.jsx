import React from 'react';

const MetricProgress = ({ label, value, max = 100, weight = null, showTier = false }) => {
  const percentage = Math.min(100, Math.max(0, (value / max) * 100));

  const getTierColor = (val) => {
    if (val >= 90) return 'bg-emerald-500';
    if (val >= 75) return 'bg-blue-500';
    if (val >= 60) return 'bg-amber-500';
    if (val >= 40) return 'bg-orange-500';
    return 'bg-rose-500';
  };

  const getTierName = (val) => {
    if (val >= 90) return 'Excellent';
    if (val >= 75) return 'Very Good';
    if (val >= 60) return 'Good';
    if (val >= 40) return 'Needs Improvement';
    return 'Critical Improvement Needed';
  };

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-xs">
        <span className="font-semibold text-slate-700">
          {label} {weight && <span className="text-slate-400 font-normal">({weight}%)</span>}
        </span>
        <div className="flex items-center gap-1.5">
          {showTier && (
            <span className="text-[10px] font-semibold text-slate-500 uppercase">
              {getTierName(value)}
            </span>
          )}
          <span className="font-bold text-slate-800">{value} / {max}</span>
        </div>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
        <div
          className={`h-full rounded-full transition-all duration-500 ${getTierColor(value)}`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
};

export default MetricProgress;
