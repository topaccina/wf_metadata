"""FastAPI server for workflow system."""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional
import uuid
import time
import asyncio
from pydantic import BaseModel

from wf_core.workflow import Workflow
from wf_core.engine import WorkflowExecutor
from wf_core.database import WorkflowDB

app = FastAPI(title="Workflow System API", version="1.0.0")

# Import and register default workflows
try:
    from api.register_workflows import setup_workflows
    setup_workflows()
except ImportError:
    pass  # Workflows can be registered manually

# Global workflow registry
workflow_registry: Dict[str, Workflow] = {}
executor = WorkflowExecutor()


def register_workflow(workflow_name: str, workflow: Workflow):
    """Register a workflow in the system (programmatic registration)."""
    workflow_registry[workflow_name] = workflow


class WorkflowRunRequest(BaseModel):
    """Request model for running a workflow."""
    parameters: Optional[Dict[str, Any]] = None


class ExternalServiceRequest(BaseModel):
    """Request model for external service simulation."""
    service_name: str
    delay: Optional[float] = 1.0
    response_data: Optional[Dict[str, Any]] = None


@app.post("/workflows/{workflow_name}/run")
async def run_workflow(workflow_name: str, request: WorkflowRunRequest = WorkflowRunRequest()):
    """
    Trigger a workflow execution.
    
    Args:
        workflow_name: Name of the workflow to run
        request: Optional parameters for the workflow
    """
    if workflow_name not in workflow_registry:
        raise HTTPException(status_code=404, detail=f"Workflow '{workflow_name}' not found")
    
    workflow = workflow_registry[workflow_name]
    
    try:
        run_id = executor.execute(workflow)
        return {
            "run_id": run_id,
            "workflow_name": workflow_name,
            "status": "started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/workflows/{workflow_name}/runs")
async def get_workflow_runs(workflow_name: str, limit: int = 50):
    """Get execution history for a workflow."""
    if workflow_name not in workflow_registry:
        raise HTTPException(status_code=404, detail=f"Workflow '{workflow_name}' not found")
    
    runs = executor.db.get_workflow_runs(workflow_name, limit=limit)
    return {"workflow_name": workflow_name, "runs": runs}


@app.get("/runs/{run_id}")
async def get_run_details(run_id: str):
    """Get detailed information about a workflow run."""
    try:
        details = executor.get_run_details(run_id)
        return details
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/external/simulate")
async def simulate_external_service(request: ExternalServiceRequest):
    """
    Simulate an external service call.
    
    This endpoint simulates calling an external service with configurable delay
    and response data. Useful for testing workflows that depend on external APIs.
    """
    # Simulate network delay
    await asyncio.sleep(request.delay)
    
    response = {
        "service_name": request.service_name,
        "status": "success",
        "data": request.response_data or {"message": "Simulated response"},
        "timestamp": time.time()
    }
    
    return response


@app.post("/workflows/register")
async def register_workflow_endpoint(workflow_name: str, workflow_data: Dict[str, Any]):
    """
    Register a workflow in the system.
    
    Note: This is a placeholder. In practice, workflows should be registered
    programmatically or loaded from configuration files.
    """
    # This endpoint would need proper implementation to create workflows from JSON
    # For now, workflows should be registered programmatically
    return {"message": "Use programmatic workflow registration for now"}


@app.get("/workflows")
async def list_workflows():
    """List all registered workflows."""
    return {
        "workflows": [
            {
                "name": name,
                "task_count": len(workflow.tasks),
                "tasks": list(workflow.tasks.keys())
            }
            for name, workflow in workflow_registry.items()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

