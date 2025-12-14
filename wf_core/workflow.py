"""Workflow definition and validation."""

from typing import Dict, List, Optional, TYPE_CHECKING
from collections import defaultdict, deque

if TYPE_CHECKING:
    from .task import Task


class Workflow:
    """Represents a workflow composed of tasks."""
    
    def __init__(self, name: str):
        self.name = name
        self.tasks: Dict[str, 'Task'] = {}
        self._validate_called = False
    
    def add_task(self, task: 'Task'):
        """Add a task to the workflow."""
        if task.name in self.tasks:
            raise ValueError(f"Task '{task.name}' already exists in workflow")
        self.tasks[task.name] = task
        self._validate_called = False
    
    def validate(self) -> bool:
        """
        Validate the workflow (check for circular dependencies).
        Returns True if valid, raises ValueError if invalid.
        """
        # Build dependency graph
        graph = defaultdict(list)
        in_degree = defaultdict(int)
        
        # Initialize all tasks
        for task_name in self.tasks:
            in_degree[task_name] = 0
        
        # Build graph and calculate in-degrees
        for task_name, task in self.tasks.items():
            for dep in task.dependencies:
                if dep not in self.tasks:
                    raise ValueError(f"Task '{task_name}' depends on unknown task '{dep}'")
                graph[dep].append(task_name)
                in_degree[task_name] += 1
        
        # Topological sort to detect cycles
        queue = deque([name for name, degree in in_degree.items() if degree == 0])
        processed = 0
        
        while queue:
            current = queue.popleft()
            processed += 1
            
            for neighbor in graph[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        if processed != len(self.tasks):
            raise ValueError("Circular dependency detected in workflow")
        
        self._validate_called = True
        return True
    
    def get_execution_order(self) -> List[str]:
        """
        Get the order in which tasks should be executed (topological sort).
        """
        if not self._validate_called:
            self.validate()
        
        # Build dependency graph
        graph = defaultdict(list)
        in_degree = defaultdict(int)
        
        for task_name in self.tasks:
            in_degree[task_name] = 0
        
        for task_name, task in self.tasks.items():
            for dep in task.dependencies:
                graph[dep].append(task_name)
                in_degree[task_name] += 1
        
        # Topological sort
        queue = deque([name for name, degree in in_degree.items() if degree == 0])
        execution_order = []
        
        while queue:
            current = queue.popleft()
            execution_order.append(current)
            
            for neighbor in graph[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return execution_order
    
    def __repr__(self):
        return f"Workflow(name='{self.name}', tasks={len(self.tasks)})"

