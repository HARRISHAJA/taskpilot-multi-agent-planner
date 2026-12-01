import { Goal, Task, LogEntry, AgentTrace, OutputFile, Session } from '../types';

const API_BASE = '/api';

export const api = {
  async healthCheck() {
    const res = await fetch(`${API_BASE}/health`);
    return res.json();
  },

  async analyzeGoal(user_prompt: string, session_id?: string, clarification_answers?: Record<string, string>) {
    const res = await fetch(`${API_BASE}/goal/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_prompt, session_id, clarification_answers }),
    });
    return res.json();
  },

  async planGoal(user_prompt: string, session_id?: string, clarification_answers?: Record<string, string>, custom_tasks?: any[]) {
    const res = await fetch(`${API_BASE}/goal/plan`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_prompt, session_id, clarification_answers, custom_tasks }),
    });
    return res.json();
  },

  async runWorkflow(user_prompt: string, session_id?: string, clarification_answers?: Record<string, string>, tasks?: any[]) {
    const res = await fetch(`${API_BASE}/workflow/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_prompt, session_id, clarification_answers, tasks }),
    });
    return res.json();
  },

  async executeSingleTask(task_id: string, goal_id: string, session_id: string) {
    const res = await fetch(`${API_BASE}/task/execute-single`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task_id, goal_id, session_id }),
    });
    return res.json();
  },

  async getTasks(goal_id?: string): Promise<Task[]> {
    const url = goal_id ? `${API_BASE}/tasks?goal_id=${encodeURIComponent(goal_id)}` : `${API_BASE}/tasks`;
    const res = await fetch(url);
    return res.json();
  },

  async getSessions(): Promise<Session[]> {
    const res = await fetch(`${API_BASE}/sessions`);
    return res.json();
  },

  async getSessionDetails(session_id: string) {
    const res = await fetch(`${API_BASE}/sessions/${encodeURIComponent(session_id)}`);
    return res.json();
  },

  async getLogs(session_id?: string): Promise<LogEntry[]> {
    const url = session_id ? `${API_BASE}/logs?session_id=${encodeURIComponent(session_id)}` : `${API_BASE}/logs`;
    const res = await fetch(url);
    return res.json();
  },

  async getTraces(session_id?: string): Promise<AgentTrace[]> {
    const url = session_id ? `${API_BASE}/traces?session_id=${encodeURIComponent(session_id)}` : `${API_BASE}/traces`;
    const res = await fetch(url);
    return res.json();
  },

  async getOutputFiles(): Promise<OutputFile[]> {
    const res = await fetch(`${API_BASE}/output-files`);
    return res.json();
  },

  async runDemo(demo_id: number) {
    const res = await fetch(`${API_BASE}/demos/${demo_id}`, {
      method: 'POST',
    });
    return res.json();
  },

  subscribeToEvents(
    session_id: string,
    onLogs: (logs: LogEntry[]) => void,
    onTraces: (traces: AgentTrace[]) => void
  ) {
    const eventSource = new EventSource(`${API_BASE}/stream/${encodeURIComponent(session_id)}`);

    eventSource.addEventListener('log', (event) => {
      try {
        const logs: LogEntry[] = JSON.parse(event.data);
        onLogs(logs);
      } catch (err) {
        console.error('Error parsing SSE logs', err);
      }
    });

    eventSource.addEventListener('trace', (event) => {
      try {
        const traces: AgentTrace[] = JSON.parse(event.data);
        onTraces(traces);
      } catch (err) {
        console.error('Error parsing SSE traces', err);
      }
    });

    return () => {
      eventSource.close();
    };
  }
};
