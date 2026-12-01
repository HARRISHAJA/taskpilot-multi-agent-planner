export type TaskPriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';

export type TaskStatus = 'PENDING' | 'IN_PROGRESS' | 'COMPLETED' | 'FAILED' | 'BLOCKED' | 'VALIDATION_FAILED';

export type AgentStatus = 'IDLE' | 'ACTIVE' | 'COMPLETED' | 'FAILED';

export type AgentName = 
  | 'coordinator'
  | 'task_analyzer'
  | 'planner'
  | 'desktop_agent'
  | 'document_agent'
  | 'browser_agent'
  | 'validation_agent'
  | 'memory_agent';

export interface Task {
  task_id: string;
  goal_id?: string;
  session_id?: string;
  title: string;
  description?: string;
  priority: TaskPriority;
  status: TaskStatus;
  estimated_duration?: string;
  deadline?: string;
  dependencies: string[];
  assigned_agent: string;
  action_type?: string;
  parameters?: Record<string, any>;
  execution_result?: Record<string, any> | null;
  validation_result?: Record<string, any> | null;
  retry_count?: number;
  step_order?: number;
  created_at?: string;
  updated_at?: string;
}

export interface Goal {
  id: string;
  session_id: string;
  user_prompt: string;
  title: string;
  summary?: string;
  status: 'PENDING' | 'IN_PROGRESS' | 'COMPLETED' | 'FAILED';
  progress: number;
  created_at: string;
  completed_at?: string;
  tasks?: Task[];
}

export interface AgentInfo {
  id: AgentName;
  name: string;
  role: string;
  icon: string;
  status: AgentStatus;
  currentAction: string;
  lastActive?: string;
}

export interface LogEntry {
  id: number;
  session_id?: string;
  goal_id?: string;
  task_id?: string;
  agent_name: string;
  log_level: 'INFO' | 'WARNING' | 'ERROR' | 'DEBUG';
  message: string;
  payload?: any;
  timestamp: string;
}

export interface AgentTrace {
  id: number;
  session_id: string;
  goal_id?: string;
  task_id?: string;
  agent_name: string;
  status: string;
  message: string;
  duration_ms: number;
  timestamp: string;
}

export interface OutputFile {
  filename: string;
  relative_path: string;
  size_bytes: number;
  modified_at: string;
  extension: string;
  download_url: string;
}

export interface Session {
  id: string;
  name: string;
  goal_summary?: string;
  status: string;
  created_at: string;
  updated_at: string;
}
