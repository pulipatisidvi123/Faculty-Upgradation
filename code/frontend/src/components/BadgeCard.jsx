import React from 'react';
import { Award, Star, BookOpen, CheckCircle, FileText, Feather, Trophy, Target, TrendingUp } from 'lucide-react';

const ICON_MAP = {
  award: Award,
  star: Star,
  'book-open': BookOpen,
  'check-circle': CheckCircle,
  'file-text': FileText,
  feather: Feather,
  trophy: Trophy,
  target: Target,
  'trending-up': TrendingUp,
};

const BadgeCard = ({ badge, isEarned = false, awardedAt = null }) => {
  const IconComponent = ICON_MAP[badge.icon] || Award;

  return (
    <div
      className={`relative flex flex-col items-center text-center p-5 rounded-xl border transition-all ${
        isEarned
          ? 'bg-gradient-to-b from-amber-50/50 to-white border-amber-200 shadow-xs'
          : 'bg-slate-50/60 border-slate-200 opacity-60 grayscale'
      }`}
    >
      <div
        className={`flex h-14 w-14 items-center justify-center rounded-2xl border mb-3 shadow-xs ${
          isEarned
            ? 'bg-gradient-to-tr from-amber-500 to-amber-300 text-white border-amber-400'
            : 'bg-slate-200 text-slate-400 border-slate-300'
        }`}
      >
        <IconComponent className="h-7 w-7" />
      </div>

      <h4 className="text-xs font-bold text-slate-800">{badge.name}</h4>
      <p className="text-[11px] text-slate-500 mt-1 line-clamp-2 leading-relaxed">{badge.description}</p>

      <div className="mt-3">
        {isEarned ? (
          <span className="inline-block rounded-full bg-emerald-100 border border-emerald-200 px-2.5 py-0.5 text-[10px] font-bold text-emerald-700">
            Earned {awardedAt ? `• ${awardedAt.split('T')[0]}` : ''}
          </span>
        ) : (
          <span className="inline-block rounded-full bg-slate-200/80 px-2.5 py-0.5 text-[10px] font-semibold text-slate-600">
            Locked
          </span>
        )}
      </div>
    </div>
  );
};

export default BadgeCard;
