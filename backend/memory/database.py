"""
SQLite Database Layer for TaskPilot.
Provides thread-safe state persistence, task history, agent traces, and session isolation.
"""
import sqlite3
import json
import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from .. import config

logger = logging.getLogger("TaskPilot.Database")

class Database:
    """Manages SQLite database connections, schema initialization, and transactional queries."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = str(db_path or config.DB_PATH)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init_db(self):
        """Initialize database tables and indexes if they do not already exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Sessions Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                goal_summary TEXT,
                status TEXT DEFAULT 'ACTIVE',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            # 2. Goals Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                user_prompt TEXT NOT NULL,
                title TEXT NOT NULL,
                summary TEXT,
                status TEXT DEFAULT 'PENDING',
                progress INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
            )
            """)

            # 3. Tasks Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT NOT NULL,
                goal_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                priority TEXT DEFAULT 'MEDIUM',
                status TEXT DEFAULT 'PENDING',
                estimated_duration TEXT,
                deadline TEXT,
                dependencies TEXT DEFAULT '[]',
                assigned_agent TEXT NOT NULL,
                action_type TEXT,
                parameters TEXT DEFAULT '{}',
                execution_result TEXT,
                validation_result TEXT,
                retry_count INTEGER DEFAULT 0,
                step_order INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (task_id, goal_id),
                FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE,
                FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
            )
            """)

            # 4. Execution Logs Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS execution_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                goal_id TEXT,
                task_id TEXT,
                agent_name TEXT NOT NULL,
                log_level TEXT DEFAULT 'INFO',
                message TEXT NOT NULL,
                payload TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            # 5. Agent Traces Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                goal_id TEXT,
                task_id TEXT,
                agent_name TEXT NOT NULL,
                status TEXT NOT NULL,
                message TEXT,
                duration_ms INTEGER DEFAULT 0,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            # 6. Pending Destructive Confirmations Table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS pending_confirmations (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                task_id TEXT NOT NULL,
                action_type TEXT NOT NULL,
                message TEXT NOT NULL,
                details TEXT DEFAULT '{}',
                status TEXT DEFAULT 'PENDING',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            conn.commit()

    # =========================================================================
    # SESSIONS
    # =========================================================================

    def create_session(self, session_id: Optional[str] = None, name: str = "New Session") -> str:
        s_id = session_id or f"sess_{uuid.uuid4().hex[:10]}"
        with self.get_connection() as conn:
            conn.execute(
                """INSERT INTO sessions (id, name, status) VALUES (?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET name = excluded.name, updated_at = CURRENT_TIMESTAMP""",
                (s_id, name, "ACTIVE")
            )
            conn.commit()
        return s_id

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
            if row:
                return dict(row)
        return None

    def list_sessions(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM sessions ORDER BY updated_at DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def update_session(self, session_id: str, **kwargs):
        set_clauses = [f"{k} = ?" for k in kwargs.keys()]
        values = list(kwargs.values()) + [datetime.now(), session_id]
        with self.get_connection() as conn:
            conn.execute(
                f"UPDATE sessions SET {', '.join(set_clauses)}, updated_at = ? WHERE id = ?",
                values
            )
            conn.commit()

    # =========================================================================
    # GOALS
    # =========================================================================

    def create_goal(self, goal_id: str, session_id: str, user_prompt: str, title: str, summary: str = "") -> str:
        with self.get_connection() as conn:
            # Ensure parent session exists
            conn.execute(
                """INSERT INTO sessions (id, name, status) VALUES (?, ?, 'ACTIVE')
                   ON CONFLICT(id) DO NOTHING""",
                (session_id, f"Session: {user_prompt[:30]}")
            )
            conn.execute(
                """INSERT INTO goals (id, session_id, user_prompt, title, summary, status, progress)
                   VALUES (?, ?, ?, ?, ?, 'IN_PROGRESS', 0)
                   ON CONFLICT(id) DO UPDATE SET
                       user_prompt = excluded.user_prompt,
                       title = excluded.title,
                       summary = excluded.summary""",
                (goal_id, session_id, user_prompt, title, summary)
            )
            conn.commit()
        return goal_id

    def get_goal(self, goal_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM goals WHERE id = ?", (goal_id,)).fetchone()
            if row:
                return dict(row)
        return None

    def list_goals(self, session_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            if session_id:
                rows = conn.execute(
                    "SELECT * FROM goals WHERE session_id = ? ORDER BY created_at DESC LIMIT ?",
                    (session_id, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM goals ORDER BY created_at DESC LIMIT ?", (limit,)
                ).fetchall()
            return [dict(r) for r in rows]

    def update_goal_progress(self, goal_id: str, progress: int, status: Optional[str] = None):
        with self.get_connection() as conn:
            if status:
                completed_at = datetime.now() if status in ["COMPLETED", "FAILED"] else None
                conn.execute(
                    "UPDATE goals SET progress = ?, status = ?, completed_at = ? WHERE id = ?",
                    (progress, status, completed_at, goal_id)
                )
            else:
                conn.execute(
                    "UPDATE goals SET progress = ? WHERE id = ?",
                    (progress, goal_id)
                )
            conn.commit()

    # =========================================================================
    # TASKS
    # =========================================================================

    def save_tasks(self, goal_id: str, session_id: str, tasks: List[Dict[str, Any]]):
        with self.get_connection() as conn:
            # Ensure parent session & goal exist
            conn.execute(
                """INSERT INTO sessions (id, name, status) VALUES (?, ?, 'ACTIVE')
                   ON CONFLICT(id) DO NOTHING""",
                (session_id, f"Session {session_id}")
            )
            conn.execute(
                """INSERT INTO goals (id, session_id, user_prompt, title, status)
                   VALUES (?, ?, 'Task batch', 'Task Execution', 'IN_PROGRESS')
                   ON CONFLICT(id) DO NOTHING""",
                (goal_id, session_id)
            )

            for idx, task in enumerate(tasks):
                t_id = task.get("task_id", f"T{idx+1:03d}")
                deps = json.dumps(task.get("dependencies", []))
                params = json.dumps(task.get("parameters", {}))
                
                conn.execute("""
                    INSERT INTO tasks (
                        task_id, goal_id, session_id, title, description, priority,
                        status, estimated_duration, deadline, dependencies,
                        assigned_agent, action_type, parameters, step_order
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(task_id, goal_id) DO UPDATE SET
                        title = excluded.title,
                        description = excluded.description,
                        priority = excluded.priority,
                        status = excluded.status,
                        dependencies = excluded.dependencies,
                        assigned_agent = excluded.assigned_agent,
                        parameters = excluded.parameters,
                        updated_at = CURRENT_TIMESTAMP
                """, (
                    t_id, goal_id, session_id,
                    task.get("title", f"Task {idx+1}"),
                    task.get("description", ""),
                    task.get("priority", "MEDIUM"),
                    task.get("status", "PENDING"),
                    task.get("estimated_duration", "10 min"),
                    task.get("deadline", None),
                    deps,
                    task.get("assigned_agent", "desktop_agent"),
                    task.get("action_type", ""),
                    params,
                    idx
                ))
            conn.commit()

    def get_task(self, task_id: str, goal_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE task_id = ? AND goal_id = ?",
                (task_id, goal_id)
            ).fetchone()
            if row:
                t = dict(row)
                t["dependencies"] = json.loads(t.get("dependencies") or "[]")
                t["parameters"] = json.loads(t.get("parameters") or "{}")
                t["execution_result"] = json.loads(t["execution_result"]) if t.get("execution_result") else None
                t["validation_result"] = json.loads(t["validation_result"]) if t.get("validation_result") else None
                return t
        return None

    def get_tasks_for_goal(self, goal_id: str) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE goal_id = ? ORDER BY step_order ASC",
                (goal_id,)
            ).fetchall()
            result = []
            for r in rows:
                t = dict(r)
                t["dependencies"] = json.loads(t.get("dependencies") or "[]")
                t["parameters"] = json.loads(t.get("parameters") or "{}")
                t["execution_result"] = json.loads(t["execution_result"]) if t.get("execution_result") else None
                t["validation_result"] = json.loads(t["validation_result"]) if t.get("validation_result") else None
                result.append(t)
            return result

    def update_task_status(
        self,
        task_id: str,
        goal_id: str,
        status: str,
        execution_result: Optional[Dict[str, Any]] = None,
        validation_result: Optional[Dict[str, Any]] = None,
        retry_count: Optional[int] = None
    ):
        with self.get_connection() as conn:
            exec_str = json.dumps(execution_result) if execution_result is not None else None
            val_str = json.dumps(validation_result) if validation_result is not None else None
            
            query = "UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP"
            params = [status]
            
            if exec_str is not None:
                query += ", execution_result = ?"
                params.append(exec_str)
            if val_str is not None:
                query += ", validation_result = ?"
                params.append(val_str)
            if retry_count is not None:
                query += ", retry_count = ?"
                params.append(retry_count)
                
            query += " WHERE task_id = ? AND goal_id = ?"
            params.extend([task_id, goal_id])
            
            conn.execute(query, params)
            conn.commit()

    # =========================================================================
    # LOGS & TRACES
    # =========================================================================

    def add_log(self, session_id: str, agent_name: str, message: str, goal_id: Optional[str] = None, task_id: Optional[str] = None, log_level: str = "INFO", payload: Optional[Any] = None):
        with self.get_connection() as conn:
            payload_str = json.dumps(payload) if payload else None
            conn.execute("""
                INSERT INTO execution_logs (session_id, goal_id, task_id, agent_name, log_level, message, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (session_id, goal_id, task_id, agent_name, log_level, message, payload_str))
            conn.commit()

    def get_logs(self, session_id: str, limit: int = 200) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM execution_logs WHERE session_id = ? ORDER BY id ASC LIMIT ?",
                (session_id, limit)
            ).fetchall()
            res = []
            for r in rows:
                d = dict(r)
                if d.get("payload"):
                    try:
                        d["payload"] = json.loads(d["payload"])
                    except Exception:
                        pass
                res.append(d)
            return res

    def add_trace(self, session_id: str, agent_name: str, status: str, message: str, goal_id: Optional[str] = None, task_id: Optional[str] = None, duration_ms: int = 0):
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO agent_traces (session_id, goal_id, task_id, agent_name, status, message, duration_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (session_id, goal_id, task_id, agent_name, status, message, duration_ms))
            conn.commit()

    def get_traces(self, session_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM agent_traces WHERE session_id = ? ORDER BY id ASC LIMIT ?",
                (session_id, limit)
            ).fetchall()
            return [dict(r) for r in rows]

# Global singleton database instance
db = Database()
