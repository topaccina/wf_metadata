"""Example workflow demonstrating the workflow system."""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from wf_core import task, Workflow, WorkflowExecutor


# Define tasks
@task(name="fetch_data")
def fetch_data():
    """Simulate fetching data from an external source."""
    print("Fetching data...")
    return {"data": [1, 2, 3, 4, 5], "source": "external_api"}


@task(name="process_data", depends_on=["fetch_data"])
def process_data(fetch_data):
    """Process the fetched data."""
    print(f"Processing data: {fetch_data}")
    processed = [x * 2 for x in fetch_data["data"]]
    return {"processed": processed, "count": len(processed)}


@task(name="validate_data", depends_on=["process_data"])
def validate_data(process_data):
    """Validate the processed data."""
    print(f"Validating data: {process_data}")
    if process_data["count"] > 0:
        return {"valid": True, "message": "Data validation passed"}
    else:
        raise ValueError("No data to validate")


@task(name="save_results", depends_on=["validate_data"])
def save_results(validate_data):
    """Save the validated results."""
    print(f"Saving results: {validate_data}")
    return {"saved": True, "location": "/data/results.json"}


def main():
    """Create and execute an example workflow."""
    # Create workflow
    workflow = Workflow("data_processing_pipeline")
    
    # Add tasks
    workflow.add_task(fetch_data)
    workflow.add_task(process_data)
    workflow.add_task(validate_data)
    workflow.add_task(save_results)
    
    # Validate workflow
    try:
        workflow.validate()
        print(f"Workflow '{workflow.name}' is valid!")
        print(f"Execution order: {workflow.get_execution_order()}")
    except ValueError as e:
        print(f"Workflow validation failed: {e}")
        return
    
    # Execute workflow
    executor = WorkflowExecutor()
    print("\nExecuting workflow...")
    run_id = executor.execute(workflow)
    print(f"Workflow execution completed! Run ID: {run_id}")
    
    # Get run details
    details = executor.get_run_details(run_id)
    print(f"\nWorkflow Run Status: {details['workflow_run']['status']}")
    print("\nTask Runs:")
    for task_run in details['task_runs']:
        print(f"  - {task_run['task_name']}: {task_run['status']}")


if __name__ == "__main__":
    main()

