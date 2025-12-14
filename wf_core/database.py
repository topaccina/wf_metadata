"""Metadata database for tracking workflow runs."""

import sqlite3
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path


class WorkflowDB:
    """Database operations for workflow metadata."""
    
    def __init__(self, db_path: str = "workflow_metadata.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Workflow runs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS workflow_runs (
                run_id TEXT PRIMARY KEY,
                workflow_name TEXT NOT NULL,
                status TEXT NOT NULL,
                start_time TEXT,
                end_time TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Task runs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_runs (
                task_run_id TEXT PRIMARY KEY,
                run_id TEXT NOT NULL,
                task_name TEXT NOT NULL,
                status TEXT NOT NULL,
                start_time TEXT,
                end_time TEXT,
                result TEXT,
                error TEXT,
                FOREIGN KEY (run_id) REFERENCES workflow_runs(run_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_workflow_run(self, run_id: str, workflow_name: str) -> None:
        """Create a new workflow run record."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO workflow_runs (run_id, workflow_name, status, start_time)
            VALUES (?, ?, ?, ?)
        """, (run_id, workflow_name, "running", datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def update_workflow_run_status(self, run_id: str, status: str) -> None:
        """Update workflow run status."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        end_time = datetime.now().isoformat() if status in ["completed", "failed"] else None
        
        if end_time:
            cursor.execute("""
                UPDATE workflow_runs 
                SET status = ?, end_time = ?
                WHERE run_id = ?
            """, (status, end_time, run_id))
        else:
            cursor.execute("""
                UPDATE workflow_runs 
                SET status = ?
                WHERE run_id = ?
            """, (status, run_id))
        
        conn.commit()
        conn.close()
    
    def create_task_run(self, task_run_id: str, run_id: str, task_name: str) -> None:
        """Create a new task run record."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO task_runs (task_run_id, run_id, task_name, status, start_time)
            VALUES (?, ?, ?, ?, ?)
        """, (task_run_id, run_id, task_name, "running", datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def update_task_run(self, task_run_id: str, status: str, result: Optional[Any] = None, 
                       error: Optional[str] = None) -> None:
        """Update task run with result or error."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        end_time = datetime.now().isoformat()
        result_json = json.dumps(result) if result is not None else None
        
        cursor.execute("""
            UPDATE task_runs 
            SET status = ?, end_time = ?, result = ?, error = ?
            WHERE task_run_id = ?
        """, (status, end_time, result_json, error, task_run_id))
        
        conn.commit()
        conn.close()
    
    def get_workflow_run(self, run_id: str) -> Optional[Dict]:
        """Get workflow run details."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM workflow_runs WHERE run_id = ?", (run_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_workflow_runs(self, workflow_name: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """Get workflow run history."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if workflow_name:
            cursor.execute("""
                SELECT * FROM workflow_runs 
                WHERE workflow_name = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (workflow_name, limit))
        else:
            cursor.execute("""
                SELECT * FROM workflow_runs 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_task_runs(self, run_id: str) -> List[Dict]:
        """Get all task runs for a workflow run."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM task_runs 
            WHERE run_id = ? 
            ORDER BY start_time
        """, (run_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]

