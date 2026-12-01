import React from 'react';
import { 
  History, 
  CheckCircle2, 
  AlertCircle, 
  Clock, 
  ChevronRight, 
  RefreshCw,
  FolderOpen
} from 'lucide-react';
import { Session } from '../types';

interface HistoryViewProps {
  sessions: Session[];
  onSelectSession: (sessionId: string) => void;
  onRefresh: () => void;
}

export const HistoryView: React.FC<HistoryViewProps> = ({
  sessions,
  onSelectSession,
  onRefresh
}) => {
  return (
    <div className="space-y-4 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-slate-100 flex items-center space-x-2">
            <History className="w-5 h-5 text-teal-400" />
            <span>Productivity Goal Audit Trail & Session History</span>
          </h2>
          <p className="text-xs text-slate-400">
            Immutable records persisted in SQLite database ensuring full task state isolation.
          </p>
        </div>

        <button
          onClick={onRefresh}
          className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700 text-xs transition-all"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh History</span>
        </button>
      </div>

      {sessions.length === 0 ? (
        <div className="glass-panel rounded-2xl p-12 text-center space-y-3 border border-slate-800">
          <FolderOpen className="w-10 h-10 text-slate-500 mx-auto" />
          <h3 className="text-sm font-semibold text-slate-300">No Past Sessions Found</h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            Executed goals and multi-agent workflows will automatically appear here with complete audit history.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
          {sessions.map((s) => {
            const isCompleted = s.status === 'COMPLETED';
            const isFailed = s.status === 'FAILED';

            return (
              <div
                key={s.id}
                onClick={() => onSelectSession(s.id)}
                className="glass-panel rounded-xl p-4 border border-slate-800 hover:border-teal-500/40 transition-all cursor-pointer group bg-[#0D1B2A]/70"
              >
                <div className="flex items-start justify-between gap-3 mb-2">
                  <div className="space-y-1">
                    <span className="font-mono text-[10px] text-teal-400 bg-teal-500/10 px-2 py-0.5 rounded border border-teal-500/20">
                      {s.id}
                    </span>
                    <h4 className="text-sm font-bold text-slate-100 group-hover:text-teal-300 transition-colors line-clamp-1">
                      {s.name}
                    </h4>
                  </div>

                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold border ${
                    isCompleted
                      ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                      : isFailed
                      ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                      : 'bg-sky-500/10 text-sky-400 border-sky-500/20'
                  }`}>
                    {isCompleted ? (
                      <CheckCircle2 className="w-2.5 h-2.5 mr-1" />
                    ) : isFailed ? (
                      <AlertCircle className="w-2.5 h-2.5 mr-1" />
                    ) : (
                      <Clock className="w-2.5 h-2.5 mr-1" />
                    )}
                    {s.status}
                  </span>
                </div>

                {s.goal_summary && (
                  <p className="text-xs text-slate-400 line-clamp-2 mb-3">
                    {s.goal_summary}
                  </p>
                )}

                <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-[11px] text-slate-400 font-mono">
                  <span>{s.created_at?.split('T')[0] || s.created_at}</span>
                  <span className="flex items-center text-teal-400 font-sans font-semibold text-xs group-hover:translate-x-0.5 transition-transform">
                    Inspect Session <ChevronRight className="w-3.5 h-3.5 ml-0.5" />
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
