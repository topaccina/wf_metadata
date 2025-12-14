# Workflow Metadata System

A basic workflow orchestration system for learning purposes. This system allows you to define Python tasks, compose them into workflows with dependencies, execute them, and track execution metadata in a database.

## Features

- **Task Definition**: Decorate Python functions as workflow tasks
- **Workflow Composition**: Create workflows with task dependencies
- **Dependency Management**: Automatic dependency resolution and validation
- **Execution Tracking**: SQLite database tracks all workflow and task runs
- **Audit Trail**: Complete execution history with task results and errors
- **REST API**: FastAPI server to trigger workflows and simulate external services

## Architecture

```
┌─────────────┐
│   Python    │
│   Tasks     │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌──────────────┐
│  Workflow   │────▶│   Engine     │
│  Definition │     │  Executor    │
└─────────────┘     └──────┬───────┘
                          │
                          ▼
                   ┌──────────────┐
                   │   Metadata  │
                   │  Database   │
                   └─────────────┘
                          │
                          ▼
                   ┌──────────────┐
                   │  FastAPI     │
                   │  Server      │
                   └──────────────┘
```

## Setup

### 1. Create Virtual Environment

```bash
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows (PowerShell):**
```bash
.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```bash
.venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Quick Start

1. **Run the example workflow directly:**
```bash
python examples/simple_workflow.py
```

The example will:
- Create a workflow with 4 tasks (fetch_data → process_data → validate_data → save_results)
- Validate the workflow dependencies
- Execute the workflow
- Display the execution results and run ID

2. **Audit workflow executions:**
```bash
python examples/audit_wf.py
```

This example shows how to:
- Retrieve workflow run details by run ID
- Access task execution results and errors
- Query the metadata database directly

3. **Start the API server:**
```bash
python -m api.server
```

4. **Test the API:**
   - Open `http://localhost:8000/docs` for interactive API documentation
   - Or use curl:
   ```bash
   curl -X POST "http://localhost:8000/workflows/example_workflow/run"
   ```

## Usage

### Basic Workflow Definition

```python
from wf_core import task, Workflow, WorkflowExecutor

# Define tasks
@task(name="fetch_data")
def fetch_data():
    return {"data": [1, 2, 3]}

@task(name="process_data", depends_on=["fetch_data"])
def process_data(fetch_data):
    return [x * 2 for x in fetch_data["data"]]

# Create workflow
workflow = Workflow("my_workflow")
workflow.add_task(fetch_data)
workflow.add_task(process_data)

# Execute
executor = WorkflowExecutor()
run_id = executor.execute(workflow)
```

### Running the API Server

From the project root directory:

```bash
python -m api.server
```

Or using uvicorn directly:

```bash
uvicorn api.server:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: `http://localhost:8000`
- Interactive docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### API Endpoints

- `POST /workflows/{workflow_name}/run` - Execute a workflow
- `GET /workflows/{workflow_name}/runs` - Get workflow execution history
- `GET /runs/{run_id}` - Get detailed run information
- `POST /external/simulate` - Simulate external service calls
- `GET /workflows` - List all registered workflows

### Example Workflows

The project includes several examples:

#### 1. Basic Workflow (`examples/simple_workflow.py`)

A complete example showing workflow definition, execution, and result retrieval:

```bash
python examples/simple_workflow.py
```

This demonstrates:
- Task definition with dependencies
- Workflow creation and validation
- Workflow execution
- Retrieving run details

#### 2. Audit Example (`examples/audit_wf.py`)

Shows how to query the metadata database for auditing:

```bash
python examples/audit_wf.py
```

This demonstrates:
- Retrieving workflow run details by run ID
- Accessing task execution results
- Direct database queries for audit trails

**Note:** Update the `run_id` variable in the file with an actual run ID from a previous execution.

#### 3. API Workflow Example (`examples/api_workflow.py`)

Example of workflow definition for API usage:

```bash
python examples/api_workflow.py
```

All example files automatically handle the Python path, so they can be run from anywhere.

## Project Structure

```
wf_metadata/
├── wf_core/
│   ├── __init__.py          # Core module exports
│   ├── task.py              # Task decorator and Task class
│   ├── workflow.py           # Workflow definition and validation
│   ├── engine.py             # Workflow execution engine
│   └── database.py          # Metadata database operations
├── api/
│   ├── __init__.py
│   ├── server.py             # FastAPI server
│   └── register_workflows.py # Workflow registration helper
├── examples/
│   ├── simple_workflow.py    # Basic workflow example
│   ├── audit_wf.py           # Auditing example
│   └── api_workflow.py       # API usage example
├── .venv/                    # Python virtual environment
├── requirements.txt
├── .gitignore
└── README.md
```

## How It Works

1. **Task Definition**: Functions are decorated with `@task` to become workflow tasks
2. **Workflow Composition**: Tasks are added to a workflow with dependencies
3. **Validation**: Workflow validates for circular dependencies
4. **Execution**: Engine resolves execution order and runs tasks sequentially
5. **Tracking**: All runs and task executions are stored in SQLite database
6. **Auditing**: Complete execution history is available for review and debugging

## Auditing and Monitoring

The system provides comprehensive audit capabilities through the metadata database:

### Querying Run Data

```python
from wf_core import WorkflowDB, WorkflowExecutor

# Get details of a specific run
executor = WorkflowExecutor()
details = executor.get_run_details(run_id)

# Direct database access
db = WorkflowDB()
workflow_run = db.get_workflow_run(run_id)
task_runs = db.get_task_runs(run_id)

# Get all runs for a workflow
runs = db.get_workflow_runs(workflow_name="my_workflow", limit=50)
```

### Available Audit Information

- **Workflow Run**: run_id, workflow_name, status, start_time, end_time
- **Task Run**: task_name, status, start_time, end_time, result (JSON), error message

See `examples/audit_wf.py` for a complete auditing example.

## Learning Objectives

This system demonstrates:
- Task-based workflow orchestration
- Dependency graph resolution (topological sort)
- State management and tracking
- REST API design
- Database schema for metadata storage
- Audit trail and execution history
- Workflow validation and error handling

## Database

The system uses SQLite to store execution metadata in `workflow_metadata.db`:

- **workflow_runs**: Tracks each workflow execution
- **task_runs**: Tracks individual task executions within workflows

The database is automatically created on first use. You can query it directly using SQL or through the provided `WorkflowDB` class methods.

## Next Steps

- Add parallel task execution
- Implement task retries
- Add workflow scheduling
- Build a UI for workflow visualization
- Add workflow versioning
- Implement workflow templates

