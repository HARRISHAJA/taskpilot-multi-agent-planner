import React from 'react';
import { 
  X, 
  Clock, 
  CheckCircle2, 
  AlertCircle, 
  RotateCw, 
  Download, 
  ShieldCheck, 
  Layers, 
  FileCode,
  FileCheck,
  Cpu,
  Monitor,
  FileText,
  Globe
} from 'lucide-react';
import { Task } from '../types';

interface TaskDetailModalProps {
  task: Task | null;
  onClose: () => void;
  onRetry: (task: Task) => void;
}

export const TaskDetailModal: React.FC<TaskDetailModalProps> = ({
  task,
  onClose,
  onRetry
}) => {
  if (!task) return null;

  const isCompleted = task.status === 'COMPLETED';
  const isFailed = task.status === 'FAILED' || task.status === 'VALIDATION_FAILED';

  const downloadUrl = task.execution_result?.file_path
    ? `/api/download/${encodeURIComponent(task.execution_result.file_path.replace(/\\/g, '/'))}`
    : task.parameters?.filename
    ? `/api/download/${encodeURIComponent(task.parameters.filename)}`
    : null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm animate-fade-in">
      <div className="bg-[#0D1B2A] border border-slate-700 rounded-2xl w-full max-w-2xl max-h-[90vh] flex flex-col overflow-hidden shadow-2xl shadow-slate-950/80">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-800 bg-slate-900/50">
          <div className="flex items-center space-x-3">
            <span className="font-mono text-xs font-bold text-teal-300 bg-teal-500/10 px-2.5 py-1 rounded-lg border border-teal-500/20">
              {task.task_id}
            </span>
            <h3 className="text-base font-bold text-slate-100 truncate max-w-md">
              {task.title}
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-6 overflow-y-auto space-y-5 text-xs text-slate-300">
          {/* Overview Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
              <span className="text-[10px] text-slate-400 block mb-1">Status</span>
              <span className="font-semibold text-slate-100">{task.status}</span>
            </div>
            <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
              <span className="text-[10px] text-slate-400 block mb-1">Priority</span>
              <span className="font-semibold text-amber-300">{task.priority}</span>
            </div>
            <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
              <span className="text-[10px] text-slate-400 block mb-1">Assigned Agent</span>
              <span className="font-semibold text-sky-300">{task.assigned_agent}</span>
            </div>
            <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800">
              <span className="text-[10px] text-slate-400 block mb-1">Estimated Time</span>
              <span className="font-semibold text-slate-200">{task.estimated_duration || '10 min'}</span>
            </div>
          </div>

          {/* Description */}
          {task.description && (
            <div className="space-y-1.5">
              <h4 className="font-semibold text-slate-400 uppercase tracking-wider text-[10px]">
                Task Description
              </h4>
              <p className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 text-slate-300 leading-relaxed">
                {task.description}
              </p>
            </div>
          )}

          {/* Action Parameters */}
          {task.parameters && Object.keys(task.parameters).length > 0 && (
            <div className="space-y-1.5">
              <h4 className="font-semibold text-slate-400 uppercase tracking-wider text-[10px] flex items-center">
                <FileCode className="w-3.5 h-3.5 mr-1 text-teal-400" />
                Operational Parameters
              </h4>
              <pre className="p-3 bg-[#060D17] rounded-xl border border-slate-800 font-mono text-[11px] text-teal-300 overflow-x-auto">
                {JSON.stringify(task.parameters, null, 2)}
              </pre>
            </div>
          )}

          {/* Validation Result Inspection */}
          {task.validation_result && (
            <div className="space-y-1.5">
              <h4 className="font-semibold text-slate-400 uppercase tracking-wider text-[10px] flex items-center">
                <ShieldCheck className="w-3.5 h-3.5 mr-1 text-emerald-400" />
                Validation Agent Verdict
              </h4>
              <div className={`p-3 rounded-xl border ${
                task.validation_result.valid
                  ? 'bg-emerald-950/20 border-emerald-500/30 text-emerald-300'
                  : 'bg-rose-950/20 border-rose-500/30 text-rose-300'
              }`}>
                <div className="flex items-center space-x-2 font-semibold mb-1">
                  {task.validation_result.valid ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  ) : (
                    <AlertCircle className="w-4 h-4 text-rose-400" />
                  )}
                  <span>{task.validation_result.valid ? 'VALIDATION PASSED' : 'VALIDATION FAILED'}</span>
                </div>
                <p className="text-[11px] text-slate-300">
                  {task.validation_result.reason}
                </p>
                {task.validation_result.metrics && (
                  <pre className="mt-2 p-2 bg-slate-900/80 rounded-lg text-[10px] font-mono text-slate-300 overflow-x-auto">
                    {JSON.stringify(task.validation_result.metrics, null, 2)}
                  </pre>
                )}
              </div>
            </div>
          )}

          {/* Execution Result */}
          {task.execution_result && (
            <div className="space-y-1.5">
              <h4 className="font-semibold text-slate-400 uppercase tracking-wider text-[10px] flex items-center">
                <FileCheck className="w-3.5 h-3.5 mr-1 text-sky-400" />
                Execution Result
              </h4>
              <pre className="p-3 bg-[#060D17] rounded-xl border border-slate-800 font-mono text-[11px] text-sky-300 overflow-x-auto">
                {JSON.stringify(task.execution_result, null, 2)}
              </pre>
            </div>
          )}
        </div>

        {/* Modal Footer */}
        <div className="flex items-center justify-between p-4 border-t border-slate-800 bg-slate-900/60">
          <div>
            {downloadUrl && isCompleted && (
              <a
                href={downloadUrl}
                download
                className="flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-teal-600/20 hover:bg-teal-600 text-teal-300 hover:text-white border border-teal-500/40 text-xs font-semibold transition-all"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download Generated Artifact</span>
              </a>
            )}
          </div>

          <div className="flex items-center space-x-2">
            {isFailed && (
              <button
                onClick={() => onRetry(task)}
                className="flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold transition-all shadow-md shadow-amber-950/40"
              >
                <RotateCw className="w-3.5 h-3.5" />
                <span>Trigger Agentic Replan & Retry</span>
              </button>
            )}
            <button
              onClick={onClose}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold transition-all border border-slate-700"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
