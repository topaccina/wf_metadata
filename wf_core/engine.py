"""Workflow execution engine."""

import uuid
from typing import Dict, Any, Optional
from .workflow import Workflow
from .database import WorkflowDB


class WorkflowExecutor:
    """Executes workflows and manages task dependencies."""
    
    def __init__(self, db: Optional[WorkflowDB] = None):
        self.db = db or WorkflowDB()
        self.task_results: Dict[str, Any] = {}
    
    def execute(self, workflow: Workflow) -> str:
        """
        Execute a workflow.
        
        Args:
            workflow: The workflow to execute
        
        Returns:
            run_id: Unique identifier for this workflow run
        """
        # Validate workflow
        workflow.validate()
        
        # Create workflow run
        run_id = str(uuid.uuid4())
        self.db.create_workflow_run(run_id, workflow.name)
        
        try:
            # Get execution order
            execution_order = workflow.get_execution_order()
            
            # Execute tasks in order
            for task_name in execution_order:
                task = workflow.tasks[task_name]
                task_run_id = str(uuid.uuid4())
                
                # Create task run record
                self.db.create_task_run(task_run_id, run_id, task_name)
                
                try:
                    # Prepare task arguments from previous results
                    # For simplicity, we pass all previous results as kwargs
                    # In a real system, you'd have a more sophisticated parameter mapping
                    task_kwargs = {}
                    for dep_name in task.dependencies:
                        if dep_name in self.task_results:
                            task_kwargs[dep_name] = self.task_results[dep_name]
                    
                    # Execute task
                    result = task(**task_kwargs)
                    self.task_results[task_name] = result
                    
                    # Update task run as completed
                    self.db.update_task_run(task_run_id, "completed", result=result)
                    
                except Exception as e:
                    # Update task run as failed
                    self.db.update_task_run(task_run_id, "failed", error=str(e))
                    
                    # Update workflow run as failed
                    self.db.update_workflow_run_status(run_id, "failed")
                    raise
            
            # Update workflow run as completed
            self.db.update_workflow_run_status(run_id, "completed")
            
        except Exception as e:
            # Ensure workflow run is marked as failed
            self.db.update_workflow_run_status(run_id, "failed")
            raise
        
        return run_id
    
    def get_run_details(self, run_id: str) -> Dict[str, Any]:
        """Get details of a workflow run including all task runs."""
        workflow_run = self.db.get_workflow_run(run_id)
        if not workflow_run:
            raise ValueError(f"Workflow run {run_id} not found")
        
        task_runs = self.db.get_task_runs(run_id)
        
        return {
            "workflow_run": workflow_run,
            "task_runs": task_runs
        }

