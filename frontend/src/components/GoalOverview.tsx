import React from 'react';
import { 
  Target, 
  Clock, 
  CheckCircle2, 
  AlertCircle, 
  Play, 
  RefreshCw, 
  FileCheck,
  TrendingUp
} from 'lucide-react';
import { Task } from '../types';

interface GoalOverviewProps {
  goalTitle: string;
  goalSummary?: string;
  tasks: Task[];
  onExecuteAll: () => void;
  onRefresh: () => void;
  isRunning: boolean;
}

export const GoalOverview: React.FC<GoalOverviewProps> = ({
  goalTitle,
  goalSummary,
  tasks,
  onExecuteAll,
  onRefresh,
  isRunning
}) => {
  const totalTasks = tasks.length;
  const completedTasks = tasks.filter((t) => t.status === 'COMPLETED').length;
  const inProgressTasks = tasks.filter((t) => t.status === 'IN_PROGRESS').length;
  const failedTasks = tasks.filter((t) => t.status === 'FAILED' || t.status === 'VALIDATION_FAILED').length;
  
  const progressPercent = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;

  return (
    <div className="glass-panel rounded-2xl p-6 border border-slate-700/60 shadow-lg space-y-5">
      {/* Title & Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center space-x-2">
            <Target className="w-5 h-5 text-teal-400" />
            <h1 className="text-lg font-bold text-slate-100 tracking-tight">
              {goalTitle || "Active Productivity Goal"}
            </h1>
          </div>
          {goalSummary && (
            <p className="text-xs text-slate-400 line-clamp-2 pl-7">
              {goalSummary}
            </p>
          )}
        </div>

        <div className="flex items-center space-x-2 self-end sm:self-auto">
          <button
            onClick={onRefresh}
            className="p-2 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-slate-400 hover:text-slate-200 border border-slate-700 text-xs transition-all"
            title="Refresh State"
          >
            <RefreshCw className="w-4 h-4" />
          </button>

          <button
            onClick={onExecuteAll}
            disabled={isRunning || totalTasks === 0}
            className="flex items-center space-x-2 px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-xs font-bold shadow-md shadow-teal-950/30 border border-teal-400/30 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isRunning ? (
              <>
                <div className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                <span>Running Workflow...</span>
              </>
            ) : (
              <>
                <Play className="w-3.5 h-3.5 fill-current" />
                <span>Run All Tasks</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="space-y-2">
        <div className="flex items-center justify-between text-xs">
          <span className="text-slate-400 font-medium flex items-center">
            <TrendingUp className="w-3.5 h-3.5 mr-1.5 text-teal-400" />
            Overall Workflow Progress
          </span>
          <span className="font-mono font-bold text-teal-300">
            {progressPercent}% Completed ({completedTasks}/{totalTasks})
          </span>
        </div>

        <div className="w-full h-3 bg-slate-800/80 rounded-full overflow-hidden p-0.5 border border-slate-700/60">
          <div
            className="h-full bg-gradient-to-r from-teal-500 via-sky-400 to-indigo-500 rounded-full transition-all duration-500 shadow-sm shadow-teal-500/50"
            style={{ width: `${progressPercent}%` }}
          />
        </div>
      </div>

      {/* Metrics Summary Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
        <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-2 rounded-lg bg-sky-500/10 text-sky-400 border border-sky-500/20">
            <FileCheck className="w-4 h-4" />
          </div>
          <div>
            <div className="text-base font-bold text-slate-100">{totalTasks}</div>
            <div className="text-[11px] text-slate-400">Total Tasks</div>
          </div>
        </div>

        <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <CheckCircle2 className="w-4 h-4" />
          </div>
          <div>
            <div className="text-base font-bold text-emerald-400">{completedTasks}</div>
            <div className="text-[11px] text-slate-400">Completed</div>
          </div>
        </div>

        <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-2 rounded-lg bg-amber-500/10 text-amber-400 border border-amber-500/20">
            <Clock className="w-4 h-4" />
          </div>
          <div>
            <div className="text-base font-bold text-amber-400">{inProgressTasks}</div>
            <div className="text-[11px] text-slate-400">In Progress</div>
          </div>
        </div>

        <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800 flex items-center space-x-3">
          <div className="p-2 rounded-lg bg-rose-500/10 text-rose-400 border border-rose-500/20">
            <AlertCircle className="w-4 h-4" />
          </div>
          <div>
            <div className="text-base font-bold text-rose-400">{failedTasks}</div>
            <div className="text-[11px] text-slate-400">Failed / Retrying</div>
          </div>
        </div>
      </div>
    </div>
  );
};
