"""Task definition and decorator."""

from typing import Callable, Any, Optional, List
from functools import wraps
import uuid


class Task:
    """Represents a workflow task."""
    
    def __init__(self, name: str, func: Callable, dependencies: Optional[List[str]] = None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.func = func
        self.dependencies = dependencies or []
        self.result: Any = None
        self.error: Optional[str] = None
        self.status: str = "pending"  # pending, running, completed, failed
    
    def __call__(self, *args, **kwargs):
        """Execute the task function."""
        self.status = "running"
        try:
            self.result = self.func(*args, **kwargs)
            self.status = "completed"
            return self.result
        except Exception as e:
            self.status = "failed"
            self.error = str(e)
            raise
    
    def __repr__(self):
        return f"Task(name='{self.name}', dependencies={self.dependencies})"


def task(name: Optional[str] = None, depends_on: Optional[List[str]] = None):
    """
    Decorator to mark a function as a workflow task.
    
    Args:
        name: Optional task name (defaults to function name)
        depends_on: List of task names this task depends on
    
    Example:
        @task(name="process_data", depends_on=["fetch_data"])
        def process(data):
            return data.upper()
    """
    def decorator(func: Callable) -> Task:
        task_name = name or func.__name__
        return Task(task_name, func, depends_on)
    
    return decorator

