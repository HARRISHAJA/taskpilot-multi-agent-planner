import React from 'react';
import { 
  Activity, 
  Terminal, 
  CheckCircle2, 
  Clock, 
  AlertCircle, 
  RotateCw,
  Cpu,
  FileText,
  Monitor,
  Globe,
  ShieldCheck,
  Database,
  Layers,
  Sparkles
} from 'lucide-react';
import { AgentTrace, LogEntry } from '../types';

interface AgentActivityTraceProps {
  traces: AgentTrace[];
  logs: LogEntry[];
  activeAgentName?: string;
  activeView: 'agents' | 'logs';
  setActiveView: (view: 'agents' | 'logs') => void;
}

export const AgentActivityTrace: React.FC<AgentActivityTraceProps> = ({
  traces,
  logs,
  activeAgentName,
  activeView,
  setActiveView
}) => {
  // 8 Core Agents
  const agentsList = [
    {
      id: 'coordinator',
      name: 'Coordinator Agent',
      icon: Sparkles,
      desc: 'Orchestrates workflow lifecycle',
      matchKeys: ['coordinator']
    },
    {
      id: 'task_analyzer',
      name: 'Task Analyzer',
      icon: Layers,
      desc: 'Decomposes intent & checks requirements',
      matchKeys: ['task analyzer', 'analyzer']
    },
    {
      id: 'planner',
      name: 'Planning Agent',
      icon: Cpu,
      desc: 'Calculates DAG schedule & assigns priorities',
      matchKeys: ['planning agent', 'planner']
    },
    {
      id: 'desktop_agent',
      name: 'Desktop Agent',
      icon: Monitor,
      desc: 'Executes verified filesystem operations',
      matchKeys: ['desktop agent', 'desktop']
    },
    {
      id: 'document_agent',
      name: 'Document Agent',
      icon: FileText,
      desc: 'Generates DOCX, XLSX & PPTX artifacts',
      matchKeys: ['document agent', 'document']
    },
    {
      id: 'browser_agent',
      name: 'Browser Agent',
      icon: Globe,
      desc: 'Performs web intelligence & research',
      matchKeys: ['browser agent', 'browser']
    },
    {
      id: 'validation_agent',
      name: 'Validation Agent',
      icon: ShieldCheck,
      desc: 'Deep structural & invariant verification',
      matchKeys: ['validation agent', 'validation']
    },
    {
      id: 'memory_agent',
      name: 'Memory Agent',
      icon: Database,
      desc: 'Enforces session persistence & state isolation',
      matchKeys: ['memory agent', 'memory']
    }
  ];

  // Helper to determine agent status from recent traces
  const getAgentLiveStatus = (matchKeys: string[]) => {
    // Find the latest trace for this agent
    const matchedTraces = traces.filter((t) =>
      matchKeys.some((k) => t.agent_name.toLowerCase().includes(k))
    );

    if (matchedTraces.length === 0) {
      return { status: 'IDLE', message: 'Waiting in standby queue...' };
    }

    const latest = matchedTraces[matchedTraces.length - 1];
    return {
      status: latest.status.toUpperCase(),
      message: latest.message || 'Processing operational state'
    };
  };

  return (
    <aside className="w-80 bg-[#0D1B2A] border-l border-slate-800 flex flex-col justify-between p-4 select-none shrink-0 overflow-hidden">
      <div className="space-y-4 flex-1 flex flex-col min-h-0">
        {/* Header Tabs */}
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <div className="flex items-center space-x-1 bg-slate-900/80 p-1 rounded-xl border border-slate-800">
            <button
              onClick={() => setActiveView('agents')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeView === 'agents'
                  ? 'bg-teal-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Activity className="w-3.5 h-3.5" />
              <span>Agents (8)</span>
            </button>

            <button
              onClick={() => setActiveView('logs')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeView === 'logs'
                  ? 'bg-teal-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Terminal className="w-3.5 h-3.5" />
              <span>Console Stream</span>
            </button>
          </div>

          <span className="text-[10px] text-teal-400 font-mono flex items-center">
            <span className="w-2 h-2 rounded-full bg-teal-400 animate-pulse mr-1" />
            Live SSE
          </span>
        </div>

        {/* View 1: 8 Core Agents Status */}
        {activeView === 'agents' && (
          <div className="space-y-2.5 overflow-y-auto pr-1 flex-1">
            {agentsList.map((agent) => {
              const live = getAgentLiveStatus(agent.matchKeys);
              const Icon = agent.icon;
              const isActive = live.status === 'ACTIVE' || activeAgentName?.toLowerCase().includes(agent.id);
              const isCompleted = live.status === 'COMPLETED';
              const isFailed = live.status === 'FAILED';

              return (
                <div
                  key={agent.id}
                  className={`p-3 rounded-xl border transition-all ${
                    isActive
                      ? 'bg-[#112238] border-teal-500/60 shadow-md shadow-teal-950/40 ring-1 ring-teal-500/30'
                      : isCompleted
                      ? 'bg-slate-900/50 border-slate-800'
                      : isFailed
                      ? 'bg-rose-950/20 border-rose-500/30'
                      : 'bg-slate-900/30 border-slate-800/60'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <div className="flex items-center space-x-2">
                      <div className={`p-1.5 rounded-lg ${
                        isActive ? 'bg-teal-500/20 text-teal-300' : 'bg-slate-800 text-slate-400'
                      }`}>
                        <Icon className="w-3.5 h-3.5" />
                      </div>
                      <span className="text-xs font-bold text-slate-200">
                        {agent.name}
                      </span>
                    </div>

                    {/* Status Pill */}
                    {isActive ? (
                      <span className="inline-flex items-center text-[10px] font-bold px-2 py-0.5 rounded-full bg-teal-500/20 text-teal-300 border border-teal-500/40 animate-pulse">
                        <span className="w-1.5 h-1.5 rounded-full bg-teal-400 mr-1 animate-ping" />
                        ACTIVE
                      </span>
                    ) : isCompleted ? (
                      <span className="inline-flex items-center text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                        <CheckCircle2 className="w-2.5 h-2.5 mr-1" />
                        DONE
                      </span>
                    ) : isFailed ? (
                      <span className="inline-flex items-center text-[10px] font-semibold px-2 py-0.5 rounded-full bg-rose-500/10 text-rose-400 border border-rose-500/20">
                        <AlertCircle className="w-2.5 h-2.5 mr-1" />
                        FAILED
                      </span>
                    ) : (
                      <span className="text-[10px] text-slate-400 font-mono">
                        IDLE
                      </span>
                    )}
                  </div>

                  <p className="text-[11px] text-slate-400 truncate pl-7">
                    {live.message}
                  </p>
                </div>
              );
            })}
          </div>
        )}

        {/* View 2: Live Streaming Console Log */}
        {activeView === 'logs' && (
          <div className="flex-1 bg-[#060D17] rounded-xl p-3 border border-slate-800 font-mono text-[11px] overflow-y-auto space-y-2">
            {logs.length === 0 ? (
              <div className="text-slate-400 text-center py-8">
                Awaiting agent log stream...
              </div>
            ) : (
              logs.map((log, idx) => (
                <div key={log.id || idx} className="space-y-0.5">
                  <div className="flex items-center space-x-2 text-[10px] text-slate-400">
                    <span className="text-teal-400 font-bold">[{log.agent_name}]</span>
                    <span>{log.timestamp ? log.timestamp.split('T')[1]?.slice(0, 8) : ''}</span>
                  </div>
                  <p className={`pl-2 ${
                    log.log_level === 'ERROR'
                      ? 'text-rose-400'
                      : log.log_level === 'WARNING'
                      ? 'text-amber-400'
                      : 'text-slate-300'
                  }`}>
                    {log.message}
                  </p>
                </div>
              ))
            )}
          </div>
        )}
      </div>

      {/* Footer Info */}
      <div className="pt-3 border-t border-slate-800 text-[11px] text-slate-400 flex items-center justify-between">
        <span>LangGraph Checkpointer</span>
        <span className="text-teal-400 font-mono">Synced</span>
      </div>
    </aside>
  );
};
