import React from 'react';
import { 
  LayoutDashboard, 
  ListTodo, 
  Activity, 
  FolderGit2, 
  History, 
  PlayCircle, 
  Settings, 
  PlusCircle, 
  Sparkles,
  Database,
  Cpu,
  CheckCircle2,
  ShieldCheck
} from 'lucide-react';

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  onNewGoal: () => void;
  onOpenDemos: () => void;
  backendOnline: boolean;
  totalGoalsCount: number;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  setActiveTab,
  onNewGoal,
  onOpenDemos,
  backendOnline,
  totalGoalsCount
}) => {
  const navItems = [
    { id: 'dashboard', label: 'Workspace Dashboard', icon: LayoutDashboard },
    { id: 'tasks', label: "Active Tasks & Plan", icon: ListTodo },
    { id: 'trace', label: 'Live Agent Activity', icon: Activity },
    { id: 'files', label: 'Generated Deliverables', icon: FolderGit2 },
    { id: 'history', label: 'Goal History & Logs', icon: History, count: totalGoalsCount },
  ];

  return (
    <aside className="w-64 bg-[#0D1B2A] border-r border-slate-800 flex flex-col justify-between p-4 select-none shrink-0">
      <div className="space-y-6">
        {/* Brand Logo */}
        <div className="flex items-center space-x-3 px-2 py-1">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#2E7D6B] to-[#1F3A5F] flex items-center justify-center shadow-lg shadow-teal-900/30 border border-teal-500/30">
            <Sparkles className="w-5 h-5 text-teal-200" />
          </div>
          <div>
            <div className="flex items-center space-x-1.5">
              <span className="font-extrabold text-lg tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-teal-400 via-sky-300 to-indigo-300">
                TaskPilot
              </span>
              <span className="text-[10px] px-1.5 py-0.5 rounded bg-teal-500/10 text-teal-300 font-semibold border border-teal-500/20">
                v1.0
              </span>
            </div>
            <p className="text-[11px] text-slate-400 font-medium truncate max-w-[140px]">
              Multi-Agent AI Framework
            </p>
          </div>
        </div>

        {/* Action Button: + New Goal */}
        <button
          onClick={onNewGoal}
          className="w-full flex items-center justify-center space-x-2 bg-gradient-to-r from-[#1F3A5F] to-[#2E7D6B] hover:from-[#172C48] hover:to-[#246556] text-white py-2.5 px-4 rounded-xl font-medium shadow-md shadow-slate-950/40 border border-teal-500/30 transition-all transform active:scale-[0.98]"
        >
          <PlusCircle className="w-4 h-4 text-teal-300" />
          <span>New Productivity Goal</span>
        </button>

        {/* Demos Quick Button */}
        <button
          onClick={onOpenDemos}
          className="w-full flex items-center justify-between px-3 py-2 rounded-lg bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/30 text-amber-300 text-xs font-semibold transition-all"
        >
          <div className="flex items-center space-x-2">
            <PlayCircle className="w-4 h-4 text-amber-400 animate-pulse" />
            <span>Official Demos (1 - 5)</span>
          </div>
          <span className="bg-amber-500/20 text-amber-200 text-[10px] px-1.5 py-0.5 rounded font-mono">
            5 Scenarios
          </span>
        </button>

        {/* Navigation Tabs */}
        <nav className="space-y-1">
          <p className="px-3 text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-2">
            Navigation
          </p>
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-[#1F3A5F] text-teal-300 shadow-sm border border-teal-500/40 font-semibold'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <Icon className={`w-4 h-4 ${isActive ? 'text-teal-400' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                </div>
                {item.count !== undefined && (
                  <span className="text-xs bg-slate-800 px-2 py-0.5 rounded-full text-slate-400 border border-slate-700">
                    {item.count}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* System Status Indicators */}
      <div className="pt-4 border-t border-slate-800/80 space-y-2.5">
        <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-800 text-xs space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="flex items-center space-x-1.5">
              <Cpu className="w-3.5 h-3.5 text-sky-400" />
              <span>Backend Core</span>
            </span>
            <span className={`inline-flex items-center px-1.5 py-0.5 rounded-full text-[10px] font-medium ${
              backendOnline ? 'bg-emerald-500/10 text-emerald-400' : 'bg-rose-500/10 text-rose-400'
            }`}>
              <span className={`w-1.5 h-1.5 rounded-full mr-1 ${backendOnline ? 'bg-emerald-400' : 'bg-rose-400'}`} />
              {backendOnline ? 'Online' : 'Offline'}
            </span>
          </div>

          <div className="flex items-center justify-between text-slate-400">
            <span className="flex items-center space-x-1.5">
              <Database className="w-3.5 h-3.5 text-indigo-400" />
              <span>SQLite Memory</span>
            </span>
            <span className="inline-flex items-center text-[10px] text-emerald-400 font-mono">
              <CheckCircle2 className="w-3 h-3 mr-1 text-emerald-400" />
              Active
            </span>
          </div>

          <div className="flex items-center justify-between text-slate-400">
            <span className="flex items-center space-x-1.5">
              <ShieldCheck className="w-3.5 h-3.5 text-teal-400" />
              <span>LangGraph State</span>
            </span>
            <span className="text-[10px] text-teal-300 font-mono">Cyclic Replan</span>
          </div>
        </div>

        <div className="text-[11px] text-slate-400 text-center">
          TaskPilot Academic & Enterprise v1.0
        </div>
      </div>
    </aside>
  );
};
