import React from 'react';
import { 
  CheckCircle2, 
  Clock, 
  AlertCircle, 
  RotateCw, 
  Play, 
  Monitor, 
  FileText, 
  Globe, 
  ShieldCheck, 
  Layers, 
  Info,
  ChevronRight,
  Sparkles
} from 'lucide-react';
import { Task, TaskPriority, TaskStatus } from '../types';

interface TaskListProps {
  tasks: Task[];
  onSelectTask: (task: Task) => void;
  onExecuteTask: (task: Task) => void;
  onRetryTask: (task: Task) => void;
}

export const TaskList: React.FC<TaskListProps> = ({
  tasks,
  onSelectTask,
  onExecuteTask,
  onRetryTask
}) => {
  const getPriorityBadge = (priority: TaskPriority) => {
    switch (priority) {
      case 'CRITICAL':
        return 'bg-rose-500/10 text-rose-400 border-rose-500/30';
      case 'HIGH':
        return 'bg-amber-500/10 text-amber-400 border-amber-500/30';
      case 'MEDIUM':
        return 'bg-sky-500/10 text-sky-400 border-sky-500/30';
      case 'LOW':
      default:
        return 'bg-slate-500/10 text-slate-400 border-slate-500/30';
    }
  };

  const getStatusBadge = (status: TaskStatus) => {
    switch (status) {
      case 'COMPLETED':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
            <CheckCircle2 className="w-3 h-3 mr-1" />
            COMPLETED
          </span>
        );
      case 'IN_PROGRESS':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-400 border border-amber-500/30 animate-pulse">
            <Clock className="w-3 h-3 mr-1 animate-spin" />
            IN PROGRESS
          </span>
        );
      case 'VALIDATION_FAILED':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-orange-500/15 text-orange-400 border border-orange-500/30">
            <RotateCw className="w-3 h-3 mr-1" />
            REPLANNING
          </span>
        );
      case 'FAILED':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-400 border border-rose-500/30">
            <AlertCircle className="w-3 h-3 mr-1" />
            FAILED
          </span>
        );
      case 'PENDING':
      default:
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-800 text-slate-400 border border-slate-700">
            <Clock className="w-3 h-3 mr-1" />
            PENDING
          </span>
        );
    }
  };

  const getAgentBadge = (agent: string) => {
    switch (agent) {
      case 'desktop_agent':
        return {
          icon: Monitor,
          label: 'Desktop Agent',
          color: 'bg-sky-500/10 text-sky-300 border-sky-500/20'
        };
      case 'document_agent':
        return {
          icon: FileText,
          label: 'Document Agent',
          color: 'bg-teal-500/10 text-teal-300 border-teal-500/20'
        };
      case 'browser_agent':
        return {
          icon: Globe,
          label: 'Browser Agent',
          color: 'bg-indigo-500/10 text-indigo-300 border-indigo-500/20'
        };
      case 'validation_agent':
        return {
          icon: ShieldCheck,
          label: 'Validation Agent',
          color: 'bg-emerald-500/10 text-emerald-300 border-emerald-500/20'
        };
      default:
        return {
          icon: Monitor,
          label: agent,
          color: 'bg-slate-500/10 text-slate-300 border-slate-500/20'
        };
    }
  };

  if (!tasks || tasks.length === 0) {
    return (
      <div className="glass-panel rounded-2xl p-12 text-center space-y-4 border border-dashed border-slate-700">
        <div className="w-12 h-12 rounded-2xl bg-teal-500/10 text-teal-400 flex items-center justify-center mx-auto border border-teal-500/20">
          <Layers className="w-6 h-6" />
        </div>
        <div className="space-y-1">
          <h3 className="text-base font-semibold text-slate-200">No Active Tasks</h3>
          <p className="text-xs text-slate-400 max-w-sm mx-auto">
            Enter a productivity goal above or click one of the quick prompt chips to decompose and generate an execution plan.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between px-1">
        <h3 className="text-sm font-semibold text-slate-300 flex items-center space-x-2">
          <span>Decomposed Tasks</span>
          <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700 font-mono">
            {tasks.length} subtasks
          </span>
        </h3>
        <span className="text-[11px] text-slate-400 font-mono">
          Topological DAG Order
        </span>
      </div>

      <div className="space-y-2.5">
        {tasks.map((task, idx) => {
          const agent = getAgentBadge(task.assigned_agent);
          const AgentIcon = agent.icon;
          const isDone = task.status === 'COMPLETED';
          const isFailed = task.status === 'FAILED' || task.status === 'VALIDATION_FAILED';

          return (
            <div
              key={task.task_id || idx}
              onClick={() => onSelectTask(task)}
              className={`glass-panel rounded-xl p-4 transition-all cursor-pointer border hover:border-teal-500/40 hover:bg-[#112238]/90 group ${
                task.status === 'IN_PROGRESS'
                  ? 'border-teal-500/60 bg-[#112238]'
                  : isDone
                  ? 'border-emerald-500/30 bg-slate-900/40'
                  : 'border-slate-800/80 bg-[#0D1B2A]/60'
              }`}
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                {/* Left: Task Info */}
                <div className="space-y-1.5 flex-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-bold text-teal-400 bg-teal-500/10 px-2 py-0.5 rounded border border-teal-500/20">
                      {task.task_id}
                    </span>

                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-md border ${getPriorityBadge(task.priority)}`}>
                      {task.priority}
                    </span>

                    <span className={`text-[10px] font-medium px-2 py-0.5 rounded-md border flex items-center space-x-1 ${agent.color}`}>
                      <AgentIcon className="w-3 h-3 mr-1" />
                      <span>{agent.label}</span>
                    </span>

                    {task.retry_count !== undefined && task.retry_count > 0 && (
                      <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 border border-amber-500/30">
                        Retry #{task.retry_count}
                      </span>
                    )}
                  </div>

                  <h4 className={`text-sm font-semibold tracking-tight truncate ${
                    isDone ? 'text-slate-300 line-through' : 'text-slate-100 group-hover:text-teal-200'
                  }`}>
                    {task.title}
                  </h4>

                  {task.description && (
                    <p className="text-xs text-slate-400 line-clamp-1">
                      {task.description}
                    </p>
                  )}

                  {/* Dependencies & Duration footer */}
                  <div className="flex flex-wrap items-center gap-3 pt-1 text-[11px] text-slate-400 font-mono">
                    {task.estimated_duration && (
                      <span className="flex items-center text-slate-400">
                        <Clock className="w-3 h-3 mr-1 text-slate-400" />
                        {task.estimated_duration}
                      </span>
                    )}

                    {task.dependencies && task.dependencies.length > 0 && (
                      <span className="flex items-center text-slate-400">
                        <Layers className="w-3 h-3 mr-1 text-indigo-400" />
                        Prerequisites: {task.dependencies.join(', ')}
                      </span>
                    )}
                  </div>
                </div>

                {/* Right: Status & Actions */}
                <div className="flex items-center space-x-2.5 self-end sm:self-center shrink-0">
                  {getStatusBadge(task.status)}

                  <div className="flex items-center space-x-1">
                    {!isDone && (
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onExecuteTask(task);
                        }}
                        className="p-1.5 rounded-lg bg-slate-800 hover:bg-teal-600 text-slate-300 hover:text-white border border-slate-700 text-xs transition-all"
                        title="Execute this single task"
                      >
                        <Play className="w-3.5 h-3.5 fill-current" />
                      </button>
                    )}

                    {isFailed && (
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onRetryTask(task);
                        }}
                        className="p-1.5 rounded-lg bg-amber-600/20 hover:bg-amber-600 text-amber-300 hover:text-white border border-amber-500/40 text-xs transition-all"
                        title="Retry Task"
                      >
                        <RotateCw className="w-3.5 h-3.5" />
                      </button>
                    )}

                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectTask(task);
                      }}
                      className="p-1.5 text-slate-400 hover:text-slate-200 transition-colors"
                      title="Inspect Details"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
