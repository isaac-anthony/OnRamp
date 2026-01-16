# Orchestration System Documentation

## Overview

The orchestration system (Layer 2) is the intelligent routing layer that connects directives (Layer 1) with execution scripts (Layer 3). It handles the complete lifecycle of onboarding tasks: reading directives, gathering inputs, executing steps, handling errors, and updating directives with learnings.

## Architecture

### Components

1. **DirectiveParser**: Parses markdown directives into structured data
2. **MCPClient**: Handles MCP server interactions (when available)
3. **ExecutionEngine**: Executes Python scripts with retry logic
4. **Orchestrator**: Main coordinator that ties everything together

### Flow

```
User Request → Orchestrator
    ↓
Read Directive (parse markdown)
    ↓
Gather Inputs (MCP/API, env vars, user)
    ↓
Order Execution Steps (from directive)
    ↓
Execute Each Step
    ├─→ MCP Operations (if available)
    ├─→ Execution Scripts
    └─→ Error Handling & Retries
    ↓
Collect Learnings from Errors
    ↓
Update Directive with Learnings
    ↓
Create Final Output
    ↓
Return Results
```

## Key Features

### 1. Directive Reading

Automatically maps tool names to directives:
- `slack` → `onboard_slack.md`
- `gmail` → `onboard_gmail.md`
- `google_sheets` → `onboard_google_sheets.md`
- etc.

Parses markdown directives to extract:
- Goal
- Inputs
- Tools/Scripts
- Process Steps
- Outputs
- Edge Cases
- Self-Annealing Notes

### 2. Input Gathering

Gathers inputs from multiple sources:
- **Environment Variables**: API keys from `.env`
- **MCP Servers**: Resources from MCP protocol (if available)
- **User Inputs**: Custom parameters passed at runtime

### 3. Step Ordering

Extracts process steps from directives and orders them sequentially. Each step includes:
- Step number
- Content/description
- Required scripts
- MCP operations (if any)

### 4. Execution

For each step:
1. Check MCP server availability
2. Execute MCP operations (if available)
3. Run execution scripts with inputs
4. Handle errors and retries
5. Collect results

**Retry Logic**:
- Maximum 3 retries per script
- Exponential backoff (1s, 2s, 4s delays)
- 5-minute timeout per execution

### 5. Error Handling

**Error Logging**:
- All errors logged to `.tmp/errors.json`
- Detailed context included (step, tool, timestamp)
- Console and file logging

**Error Recovery**:
- Automatic retries for transient failures
- Graceful degradation when MCP unavailable
- Partial success handling (some steps succeed, others fail)

### 6. Self-Annealing

**Learning Collection**:
- Errors are analyzed and converted to learnings
- Learnings stored in `.tmp/learnings.json`
- Learnings appended to directive's "Self-Annealing Notes" section

**Directive Updates**:
- Automatically updates directive markdown files
- Preserves existing content
- Adds new learnings to Self-Annealing Notes section

### 7. Output Generation

Creates final deliverables:
- **Markdown Guide**: `.tmp/{tool}/onboarding_guide.md`
- **JSON Summary**: `.tmp/{tool}/summary.json`
- Includes execution results, errors, and learnings

## Usage Examples

### Command Line

```bash
# Basic usage
python orchestration/router.py slack

# With custom inputs
python orchestration/router.py gmail '{"employee_name": "John Doe", "role": "Sales"}'
```

### Python API

```python
from orchestration.router import Orchestrator

orchestrator = Orchestrator()

# Run orchestration
result = orchestrator.orchestrate('slack', {
    'employee_name': 'Jane Smith',
    'role': 'Marketing'
})

# Check results
if result['status'] == 'success':
    print(f"Guide created: {result['final_output']['output_path']}")
else:
    print(f"Errors: {result.get('execution_results')}")
```

## Error Handling Patterns

### Retry Strategy

```python
# Automatic retries with exponential backoff
for attempt in range(1, max_retries + 1):
    try:
        result = execute_script(script_name, inputs)
        if result['status'] == 'success':
            return result
    except Exception as e:
        if attempt < max_retries:
            time.sleep(retry_delay * attempt)  # Exponential backoff
            continue
        raise
```

### Learning Collection

```python
# Errors become learnings
if result.get('errors'):
    for error in result['errors']:
        learning = f"Step {step_num} error: {error['error']}"
        learnings.append(learning)

# Learnings update directives
orchestrator.update_directive_with_learnings(
    directive_name, 
    learnings
)
```

## MCP Integration

The system checks for MCP server availability and uses MCP when possible:

```python
# Check MCP availability
mcp_available = mcp_client.check_mcp_server_available(tool)

# Use MCP if available, fallback to direct API
if mcp_available:
    resources = mcp_client.list_mcp_resources(tool)
else:
    # Use direct API client
    result = execute_script('api_client', inputs)
```

## Execution Script Requirements

Execution scripts should:
1. Read JSON inputs from stdin
2. Output JSON results to stdout
3. Handle errors gracefully
4. Return structured results

Example:
```python
import json
import sys

def main():
    inputs = json.load(sys.stdin)
    # Process...
    result = {'status': 'success', 'data': {...}}
    print(json.dumps(result))

if __name__ == "__main__":
    main()
```

## Logging

Logs are written to:
- **File**: `.tmp/orchestration.log`
- **Console**: Real-time output
- **Errors**: `.tmp/errors.json`
- **Learnings**: `.tmp/learnings.json`

## Status Codes

- `success`: All steps completed successfully
- `partial`: Some steps succeeded, some failed
- `error`: All steps failed or critical error occurred

## Best Practices

1. **Error Handling**: Always log errors with context
2. **Retries**: Use exponential backoff for transient failures
3. **Learnings**: Convert errors to actionable learnings
4. **Outputs**: Create both human-readable and machine-readable outputs
5. **Directive Updates**: Preserve existing directive content when updating

## Future Enhancements

- Parallel step execution (where steps are independent)
- Caching of API responses
- More sophisticated MCP integration
- Real-time progress updates
- Webhook notifications for completion
- Integration with Google Sheets/Docs API for direct deliverable creation
