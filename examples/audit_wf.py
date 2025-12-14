import sys
from pathlib import Path
import json

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from wf_core.database import WorkflowDB
from wf_core.engine import WorkflowExecutor
import json

run_id = "7ef415fb-b647-4e1b-8e19-e870edbd5c72"

# Initialize database
db = WorkflowDB()

# Method 1: Using WorkflowExecutor (convenient wrapper)
executor = WorkflowExecutor()


details = executor.get_run_details(run_id)
print("Workflow Run Info -method 1:")
print(f"  Run ID: {details['workflow_run']['run_id']}")
print(f"  Workflow: {details['workflow_run']['workflow_name']}")
print(f"  Status: {details['workflow_run']['status']}")
print(f"  Started: {details['workflow_run']['start_time']}")
print(f"  Ended: {details['workflow_run']['end_time']}")

print("\nTask Executions:")
for task_run in details['task_runs']:
    print(f"  Task: {task_run['task_name']}")
    print(f"    Status: {task_run['status']}")
    print(f"    Started: {task_run['start_time']}")
    print(f"    Ended: {task_run['end_time']}")
    if task_run['result']:
        result = json.loads(task_run['result'])
        print(f"    Result: {result}")
    if task_run['error']:
        print(f"    Error: {task_run['error']}")

# Method 2: Direct database access (more control)
print("Workflow Run Info -method 2:")
workflow_run = db.get_workflow_run(run_id)
task_runs = db.get_task_runs(run_id)