import React, { useState, useEffect, useRef } from 'react';
import { Sidebar } from './components/Sidebar';
import { GoalInputHero } from './components/GoalInputHero';
import { GoalOverview } from './components/GoalOverview';
import { TaskList } from './components/TaskList';
import { AgentActivityTrace } from './components/AgentActivityTrace';
import { TaskDetailModal } from './components/TaskDetailModal';
import { FileExplorerView } from './components/FileExplorerView';
import { HistoryView } from './components/HistoryView';
import { DemosModal } from './components/DemosModal';
import { ClarificationModal } from './components/ClarificationModal';
import { ConfirmationModal } from './components/ConfirmationModal';
import { api } from './services/api';
import { Goal, Task, LogEntry, AgentTrace, OutputFile, Session } from './types';

export const App: React.FC = () => {
  // Navigation
  const [activeTab, setActiveTab] = useState<'dashboard' | 'tasks' | 'trace' | 'files' | 'history'>('dashboard');
  const [activeRightView, setActiveRightView] = useState<'agents' | 'logs'>('agents');

  // Core State
  const [currentGoal, setCurrentGoal] = useState<Goal | null>(null);
  const [currentSessionId, setCurrentSessionId] = useState<string>('');
  const [tasks, setTasks] = useState<Task[]>([]);
  const [traces, setTraces] = useState<AgentTrace[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [outputFiles, setOutputFiles] = useState<OutputFile[]>([]);
  const [sessions, setSessions] = useState<Session[]>([]);

  // Modals & Drawers
  const [selectedTask, setSelectedTask] = useState<Task | null>(null);
  const [isDemosModalOpen, setIsDemosModalOpen] = useState(false);
  const [isClarificationModalOpen, setIsClarificationModalOpen] = useState(false);
  const [clarificationQuestions, setClarificationQuestions] = useState<string[]>([]);
  const [clarificationReason, setClarificationReason] = useState<string>('');
  const [pendingPrompt, setPendingPrompt] = useState<string>('');
  const [isConfirmationModalOpen, setIsConfirmationModalOpen] = useState(false);
  const [confirmationMessage, setConfirmationMessage] = useState('');

  // Status
  const [isLoading, setIsLoading] = useState(false);
  const [backendOnline, setBackendOnline] = useState(true);

  // SSE Stream unsubscribe ref
  const unsubscribeSseRef = useRef<(() => void) | null>(null);

  // Initial Load
  useEffect(() => {
    checkHealth();
    refreshSessions();
    refreshFiles();
  }, []);

  const checkHealth = async () => {
    try {
      const res = await api.healthCheck();
      if (res && res.status === 'healthy') {
        setBackendOnline(true);
      }
    } catch {
      setBackendOnline(false);
    }
  };

  const refreshSessions = async () => {
    try {
      const s = await api.getSessions();
      setSessions(s);
    } catch (e) {
      console.warn('Failed to load sessions', e);
    }
  };

  const refreshFiles = async () => {
    try {
      const f = await api.getOutputFiles();
      setOutputFiles(f);
    } catch (e) {
      console.warn('Failed to load files', e);
    }
  };

  // Start SSE listener when session_id is active
  useEffect(() => {
    if (!currentSessionId) return;

    if (unsubscribeSseRef.current) {
      unsubscribeSseRef.current();
    }

    const unsub = api.subscribeToEvents(
      currentSessionId,
      (newLogs) => {
        setLogs((prev) => {
          const ids = new Set(prev.map((l) => l.id));
          const additions = newLogs.filter((l) => !ids.has(l.id));
          return [...prev, ...additions];
        });
      },
      (newTraces) => {
        setTraces((prev) => {
          const ids = new Set(prev.map((t) => t.id));
          const additions = newTraces.filter((t) => !ids.has(t.id));
          return [...prev, ...additions];
        });
      }
    );

    unsubscribeSseRef.current = unsub;

    return () => {
      if (unsubscribeSseRef.current) {
        unsubscribeSseRef.current();
      }
    };
  }, [currentSessionId]);

  // Periodic task status polling while running
  useEffect(() => {
    if (!isLoading || !currentGoal) return;
    const interval = setInterval(async () => {
      try {
        const updatedTasks = await api.getTasks(currentGoal.id);
        if (updatedTasks && updatedTasks.length > 0) {
          setTasks(updatedTasks);
        }
      } catch {}
    }, 1000);
    return () => clearInterval(interval);
  }, [isLoading, currentGoal]);

  // =========================================================================
  // USER ACTIONS
  // =========================================================================

  const handleGeneratePlan = async (prompt: string, clarifications?: Record<string, string>) => {
    setIsLoading(true);
    try {
      // 1. Analyze first to check for ambiguities
      const analysis = await api.analyzeGoal(prompt, currentSessionId || undefined, clarifications);
      
      if (analysis.clarification_needed && !clarifications) {
        setClarificationQuestions(analysis.questions || []);
        setClarificationReason(analysis.reason || '');
        setPendingPrompt(prompt);
        setIsClarificationModalOpen(true);
        setIsLoading(false);
        return;
      }

      setCurrentSessionId(analysis.session_id);

      // 2. Build Plan
      const planRes = await api.planGoal(prompt, analysis.session_id, clarifications, analysis.tasks);
      const planTasks = planRes.plan?.tasks || [];
      
      setTasks(planTasks);
      setCurrentGoal({
        id: planRes.goal_id,
        session_id: planRes.session_id,
        user_prompt: prompt,
        title: analysis.goal_title || prompt,
        summary: analysis.goal_summary || 'Task plan generated.',
        status: 'PENDING',
        progress: 0,
        created_at: new Date().toISOString()
      });

      refreshSessions();
    } catch (err) {
      console.error('Plan generation failed:', err);
      alert('Failed to generate task plan. Check backend connection.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRunWorkflow = async (prompt: string, clarifications?: Record<string, string>) => {
    setIsLoading(true);
    try {
      const res = await api.runWorkflow(prompt, currentSessionId || undefined, clarifications);
      
      if (res.session_id) {
        setCurrentSessionId(res.session_id);
      }

      if (res.tasks) {
        setTasks(res.tasks);
      }

      setCurrentGoal({
        id: res.goal_id || `goal_${Date.now()}`,
        session_id: res.session_id,
        user_prompt: prompt,
        title: prompt,
        summary: res.final_response || 'Workflow completed.',
        status: 'COMPLETED',
        progress: 100,
        created_at: new Date().toISOString()
      });

      refreshFiles();
      refreshSessions();
    } catch (err) {
      console.error('Workflow execution failed:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleExecuteSingleTask = async (task: Task) => {
    if (!currentGoal || !currentSessionId) return;
    try {
      // Optimistic update
      setTasks((prev) =>
        prev.map((t) => (t.task_id === task.task_id ? { ...t, status: 'IN_PROGRESS' } : t))
      );

      const res = await api.executeSingleTask(task.task_id, currentGoal.id, currentSessionId);
      
      setTasks((prev) =>
        prev.map((t) =>
          t.task_id === task.task_id
            ? {
                ...t,
                status: res.status,
                execution_result: res.execution_result,
                validation_result: res.validation_result
              }
            : t
        )
      );

      refreshFiles();
    } catch (err) {
      console.error('Single task execution failed:', err);
    }
  };

  const handleRetryTask = (task: Task) => {
    handleExecuteSingleTask(task);
  };

  const handleRunDemo = async (demoId: number) => {
    setIsDemosModalOpen(false);
    setIsLoading(true);
    try {
      const res = await api.runDemo(demoId);
      if (res.session_id) {
        setCurrentSessionId(res.session_id);
      }
      if (res.tasks) {
        setTasks(res.tasks);
      }
      setCurrentGoal({
        id: res.goal_id || `demo_${demoId}`,
        session_id: res.session_id,
        user_prompt: `Official Demo ${demoId}`,
        title: `Demo ${demoId} Execution`,
        summary: res.final_response || 'Demo scenario completed successfully.',
        status: 'COMPLETED',
        progress: 100,
        created_at: new Date().toISOString()
      });

      refreshFiles();
      refreshSessions();
    } catch (err) {
      console.error('Demo execution error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectSession = async (sessionId: string) => {
    setIsLoading(true);
    try {
      const details = await api.getSessionDetails(sessionId);
      setCurrentSessionId(sessionId);
      if (details.goals && details.goals.length > 0) {
        const latestGoal = details.goals[0];
        setCurrentGoal(latestGoal);
      }
      if (details.tasks) {
        setTasks(details.tasks);
      }
      if (details.logs) {
        setLogs(details.logs);
      }
      if (details.traces) {
        setTraces(details.traces);
      }
      setActiveTab('dashboard');
    } catch (e) {
      console.error('Failed to load session details', e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewGoal = () => {
    setCurrentGoal(null);
    setTasks([]);
    setTraces([]);
    setLogs([]);
    setCurrentSessionId('');
    setActiveTab('dashboard');
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0B132B] text-slate-100 font-sans">
      {/* 1. Left Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={(t) => setActiveTab(t as any)}
        onNewGoal={handleNewGoal}
        onOpenDemos={() => setIsDemosModalOpen(true)}
        backendOnline={backendOnline}
        totalGoalsCount={sessions.length}
      />

      {/* 2. Center Workspace Panel */}
      <main className="flex-1 flex flex-col min-w-0 overflow-y-auto p-6 space-y-6">
        {/* Top Goal Input Hero */}
        <GoalInputHero
          onGeneratePlan={handleGeneratePlan}
          onRunWorkflow={handleRunWorkflow}
          isLoading={isLoading}
        />

        {/* Tab Views */}
        {activeTab === 'dashboard' && (
          <div className="space-y-6">
            {currentGoal && (
              <GoalOverview
                goalTitle={currentGoal.title}
                goalSummary={currentGoal.summary}
                tasks={tasks}
                onExecuteAll={() => handleRunWorkflow(currentGoal.user_prompt)}
                onRefresh={() => refreshSessions()}
                isRunning={isLoading}
              />
            )}

            <TaskList
              tasks={tasks}
              onSelectTask={(t) => setSelectedTask(t)}
              onExecuteTask={handleExecuteSingleTask}
              onRetryTask={handleRetryTask}
            />
          </div>
        )}

        {activeTab === 'tasks' && (
          <div className="space-y-6">
            {currentGoal && (
              <GoalOverview
                goalTitle={currentGoal.title}
                goalSummary={currentGoal.summary}
                tasks={tasks}
                onExecuteAll={() => handleRunWorkflow(currentGoal.user_prompt)}
                onRefresh={() => refreshSessions()}
                isRunning={isLoading}
              />
            )}
            <TaskList
              tasks={tasks}
              onSelectTask={(t) => setSelectedTask(t)}
              onExecuteTask={handleExecuteSingleTask}
              onRetryTask={handleRetryTask}
            />
          </div>
        )}

        {activeTab === 'files' && (
          <FileExplorerView
            files={outputFiles}
            onRefresh={refreshFiles}
          />
        )}

        {activeTab === 'history' && (
          <HistoryView
            sessions={sessions}
            onSelectSession={handleSelectSession}
            onRefresh={refreshSessions}
          />
        )}

        {activeTab === 'trace' && (
          <div className="glass-panel rounded-2xl p-6 border border-slate-700/60 space-y-4">
            <h2 className="text-base font-bold text-slate-100">Live Agent Reasoning Trace</h2>
            <p className="text-xs text-slate-400">
              Full step-by-step trace stream across Coordinator, Task Analyzer, Planner, Workers, and Validation nodes.
            </p>
            <div className="bg-[#060D17] rounded-xl p-4 font-mono text-xs text-slate-300 max-h-[600px] overflow-y-auto space-y-2">
              {traces.map((t, idx) => (
                <div key={t.id || idx} className="flex items-start space-x-3 p-2 rounded-lg bg-slate-900/60 border border-slate-800">
                  <span className="text-teal-400 font-bold shrink-0">[{t.agent_name}]</span>
                  <span className="text-slate-200 flex-1">{t.message}</span>
                  <span className="text-[10px] text-slate-500 shrink-0">{t.status}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      {/* 3. Right Sidebar: Live Agent Activity Trace & Console */}
      <AgentActivityTrace
        traces={traces}
        logs={logs}
        activeView={activeRightView}
        setActiveView={setActiveRightView}
      />

      {/* Modals & Dialogs */}
      <TaskDetailModal
        task={selectedTask}
        onClose={() => setSelectedTask(null)}
        onRetry={handleRetryTask}
      />

      <DemosModal
        isOpen={isDemosModalOpen}
        onClose={() => setIsDemosModalOpen(false)}
        onRunDemo={handleRunDemo}
        isLoading={isLoading}
      />

      <ClarificationModal
        isOpen={isClarificationModalOpen}
        questions={clarificationQuestions}
        reason={clarificationReason}
        onSubmit={(answers) => {
          setIsClarificationModalOpen(false);
          handleGeneratePlan(pendingPrompt, answers);
        }}
        onCancel={() => setIsClarificationModalOpen(false)}
      />

      <ConfirmationModal
        isOpen={isConfirmationModalOpen}
        message={confirmationMessage}
        onConfirm={() => setIsConfirmationModalOpen(false)}
        onCancel={() => setIsConfirmationModalOpen(false)}
      />
    </div>
  );
};

export default App;
