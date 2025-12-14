"""Helper script to register workflows with the API server."""

from wf_core import task, Workflow
from api.server import register_workflow


# Example workflow tasks
@task(name="fetch_data")
def fetch_data():
    """Simulate fetching data."""
    return {"data": [1, 2, 3, 4, 5], "source": "api"}


@task(name="process_data", depends_on=["fetch_data"])
def process_data(fetch_data):
    """Process the fetched data."""
    processed = [x * 2 for x in fetch_data["data"]]
    return {"processed": processed, "count": len(processed)}


@task(name="save_results", depends_on=["process_data"])
def save_results(process_data):
    """Save the processed results."""
    return {"saved": True, "results": process_data}


def setup_workflows():
    """Register workflows with the API server."""
    # Create and register example workflow
    workflow = Workflow("example_workflow")
    workflow.add_task(fetch_data)
    workflow.add_task(process_data)
    workflow.add_task(save_results)
    
    workflow.validate()
    register_workflow("example_workflow", workflow)
    
    print("Registered workflow: example_workflow")
    print(f"Tasks: {list(workflow.tasks.keys())}")


if __name__ == "__main__":
    setup_workflows()

