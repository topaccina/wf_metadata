"""Quick test to verify the workflow system works."""

from wf_core import task, Workflow, WorkflowExecutor


@task(name="test_task")
def test_task():
    return "Hello, Workflow!"


def test_basic_workflow():
    """Test basic workflow functionality."""
    print("Testing basic workflow system...")
    
    # Create workflow
    workflow = Workflow("test_workflow")
    workflow.add_task(test_task)
    
    # Validate
    try:
        workflow.validate()
        print("✓ Workflow validation passed")
    except Exception as e:
        print(f"✗ Workflow validation failed: {e}")
        return False
    
    # Execute
    try:
        executor = WorkflowExecutor()
        run_id = executor.execute(workflow)
        print(f"✓ Workflow executed successfully. Run ID: {run_id}")
        
        # Check results
        details = executor.get_run_details(run_id)
        if details['workflow_run']['status'] == 'completed':
            print("✓ Workflow completed successfully")
            return True
        else:
            print(f"✗ Workflow status: {details['workflow_run']['status']}")
            return False
    except Exception as e:
        print(f"✗ Workflow execution failed: {e}")
        return False


if __name__ == "__main__":
    success = test_basic_workflow()
    exit(0 if success else 1)

