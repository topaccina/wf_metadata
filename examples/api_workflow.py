"""Example of using workflows with the API server."""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import requests
from wf_core import task, Workflow

# Define tasks
@task(name="fetch_data")
def fetch_data():
    """Simulate fetching data."""
    return {"data": [1, 2, 3, 4, 5]}


@task(name="process_data", depends_on=["fetch_data"])
def process_data(fetch_data):
    """Process the fetched data."""
    processed = [x * 2 for x in fetch_data["data"]]
    return {"processed": processed}


@task(name="save_results", depends_on=["process_data"])
def save_results(process_data):
    """Save the processed results."""
    return {"saved": True, "results": process_data}


def register_and_run_workflow():
    """Register a workflow and run it via API."""
    # Create workflow
    workflow = Workflow("api_example_workflow")
    workflow.add_task(fetch_data)
    workflow.add_task(process_data)
    workflow.add_task(save_results)
    
    # Validate
    workflow.validate()
    
    # Note: In a real scenario, you'd serialize the workflow and send it to the API
    # For this example, we'll show how to use the API endpoints
    # The workflow would need to be registered in the API server code
    
    print("To use this workflow with the API:")
    print("1. Start the API server: python -m api.server")
    print("2. Register the workflow in the server code")
    print("3. Call POST /workflows/api_example_workflow/run")


if __name__ == "__main__":
    register_and_run_workflow()

