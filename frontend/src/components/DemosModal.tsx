import React from 'react';
import { 
  X, 
  Play, 
  GraduationCap, 
  Table, 
  FolderTree, 
  Presentation, 
  RotateCw, 
  CheckCircle2,
  Sparkles,
  ArrowRight
} from 'lucide-react';

interface DemosModalProps {
  isOpen: boolean;
  onClose: () => void;
  onRunDemo: (demoId: number) => void;
  isLoading: boolean;
}

export const DemosModal: React.FC<DemosModalProps> = ({
  isOpen,
  onClose,
  onRunDemo,
  isLoading
}) => {
  if (!isOpen) return null;

  const demos = [
    {
      id: 1,
      title: 'Demo 1: Final Year Project Submission',
      icon: GraduationCap,
      prompt: 'Prepare my final year project for submission.',
      color: 'from-sky-500/20 to-teal-500/20 text-sky-300 border-sky-500/30',
      expected: 'Goal Analyzer creates structured tasks. Desktop Agent provisions workspace folders. Document Agent builds Word report (.docx), Defense deck (.pptx), and Excel checklist (.xlsx). Validation Agent confirms integrity.'
    },
    {
      id: 2,
      title: 'Demo 2: 10-Task Excel Project Tracker',
      icon: Table,
      prompt: 'Create a project task tracker in Excel with 10 tasks.',
      color: 'from-emerald-500/20 to-teal-500/20 text-emerald-300 border-emerald-500/30',
      expected: 'Document Agent generates output/Project_Task_Tracker.xlsx with headers, formulas, and exactly 10 structured task records. Validation Agent verifies sheet existence and row counts.'
    },
    {
      id: 3,
      title: 'Demo 3: Workspace Directory Organization',
      icon: FolderTree,
      prompt: 'Organize my project folder.',
      color: 'from-indigo-500/20 to-blue-500/20 text-indigo-300 border-indigo-500/30',
      expected: 'Desktop Agent inspects directory, establishes categorized subfolders (Documents, Images, Source_Code, Data), and sorts files. Validation Agent verifies folder structure.'
    },
    {
      id: 4,
      title: 'Demo 4: 5-Slide AI Architecture Presentation',
      icon: Presentation,
      prompt: 'Create a 5-slide presentation about my AI project.',
      color: 'from-amber-500/20 to-orange-500/20 text-amber-300 border-amber-500/30',
      expected: 'Document Agent builds output/AI_Project_Presentation.pptx with exactly 5 styled slides, title cards, and content bullets. Validation Agent verifies slide count and content volume.'
    },
    {
      id: 5,
      title: 'Demo 5: Forced Validation Failure & Automatic Replanning',
      icon: RotateCw,
      prompt: 'Create a 5-slide presentation about my AI project (Forced Validation Replan Demo)',
      color: 'from-rose-500/20 to-amber-500/20 text-rose-300 border-rose-500/30',
      expected: 'CRITICAL DEMO: Agent intentionally generates only 2 slides on attempt #1. Validation Agent rejects output (Expected 5 slides, found 2). State machine triggers Replanning Node. Document Agent regenerates 5 slides. Validation passes with 100% success!'
    }
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-md animate-fade-in">
      <div className="bg-[#0D1B2A] border border-slate-700 rounded-2xl w-full max-w-3xl max-h-[90vh] flex flex-col overflow-hidden shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-800 bg-slate-900/60">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-xl bg-amber-500/10 text-amber-400 border border-amber-500/20">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-100">
                Official Multi-Agent Demo Scenarios
              </h3>
              <p className="text-xs text-slate-400">
                Click any scenario below to automatically run the full multi-agent orchestration and verification pipeline.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Demos List */}
        <div className="p-6 overflow-y-auto space-y-4">
          {demos.map((d) => {
            const Icon = d.icon;
            return (
              <div
                key={d.id}
                className="glass-panel rounded-xl p-4 border border-slate-800 hover:border-teal-500/40 transition-all bg-[#0A1626]/80 flex flex-col sm:flex-row sm:items-center justify-between gap-4 group"
              >
                <div className="space-y-1.5 flex-1">
                  <div className="flex items-center space-x-2">
                    <div className={`p-1.5 rounded-lg bg-gradient-to-br border ${d.color}`}>
                      <Icon className="w-4 h-4" />
                    </div>
                    <h4 className="text-sm font-bold text-slate-100 group-hover:text-teal-300 transition-colors">
                      {d.title}
                    </h4>
                  </div>

                  <div className="p-2 bg-slate-900/60 rounded-lg border border-slate-800/80 font-mono text-[11px] text-teal-300">
                    "{d.prompt}"
                  </div>

                  <p className="text-[11px] text-slate-400 leading-relaxed">
                    <strong className="text-slate-300">Expected Workflow:</strong> {d.expected}
                  </p>
                </div>

                <button
                  disabled={isLoading}
                  onClick={() => onRunDemo(d.id)}
                  className="flex items-center justify-center space-x-2 px-4 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-xs font-bold shadow-md shadow-teal-950/40 border border-teal-400/30 transition-all transform active:scale-95 disabled:opacity-50 shrink-0 self-end sm:self-center"
                >
                  <Play className="w-3.5 h-3.5 fill-current" />
                  <span>Run Demo {d.id}</span>
                </button>
              </div>
            );
          })}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-800 bg-slate-900/50 flex justify-end">
          <button
            onClick={onClose}
            className="px-5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold transition-all border border-slate-700"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
