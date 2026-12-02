import React from 'react';
import { AlertCircle, CheckCircle2, Info, XCircle } from 'lucide-react';

const Alert = ({ type = 'info', message, title, onClose = null }) => {
  const styles = {
    info: 'bg-blue-50 text-blue-800 border-blue-200',
    success: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    warning: 'bg-amber-50 text-amber-800 border-amber-200',
    error: 'bg-rose-50 text-rose-800 border-rose-200',
  };

  const icons = {
    info: <Info className="h-4 w-4 text-blue-600 shrink-0" />,
    success: <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0" />,
    warning: <AlertCircle className="h-4 w-4 text-amber-600 shrink-0" />,
    error: <XCircle className="h-4 w-4 text-rose-600 shrink-0" />,
  };

  if (!message) return null;

  return (
    <div className={`flex items-start gap-3 p-3.5 rounded-xl border text-xs ${styles[type] || styles.info}`}>
      <div className="mt-0.5">{icons[type] || icons.info}</div>
      <div className="flex-1">
        {title && <p className="font-bold mb-0.5">{title}</p>}
        <p className="leading-relaxed">{message}</p>
      </div>
      {onClose && (
        <button onClick={onClose} className="text-slate-400 hover:text-slate-600 font-bold ml-2">
          ✕
        </button>
      )}
    </div>
  );
};

export default Alert;
