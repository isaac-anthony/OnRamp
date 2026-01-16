# Orchestration Router

The orchestration router (Layer 2) coordinates between directives (Layer 1) and execution scripts (Layer 3).

## Features

- **Directive Reading**: Automatically reads and parses markdown directives
- **Input Gathering**: Collects inputs from MCP/API, environment variables, and user
- **Step Ordering**: Orders execution steps based on directive process flow
- **Error Handling**: Logs errors, implements retries with exponential backoff
- **Self-Annealing**: Updates directives with learnings from errors and execution
- **Final Output**: Creates deliverable documents for the onboardee

## Usage

### Command Line

```bash
# Run orchestration for a specific tool
python orchestration/router.py slack

# With custom inputs
python orchestration/router.py gmail '{"employee_name": "John Doe", "role": "Sales"}'
```

### Python API

```python
from orchestration.router import Orchestrator

orchestrator = Orchestrator()
result = orchestrator.orchestrate('slack', {
    'employee_name': 'John Doe',
    'role': 'Sales'
})

print(result)
```

## Available Tools

- `slack` - Slack workspace onboarding
- `gmail` - Gmail onboarding
- `google_sheets` - Google Sheets onboarding
- `google_calendar` - Google Calendar onboarding
- `smartsuite` - SmartSuite onboarding
- `trello` - Trello onboarding

## How It Works

1. **Read Directive**: Parses the appropriate directive markdown file
2. **Gather Inputs**: Collects API keys, MCP resources, and user inputs
3. **Order Steps**: Extracts process steps from directive and orders them
4. **Execute Steps**: Runs execution scripts with proper error handling
5. **Handle Errors**: Logs errors, retries failed operations, collects learnings
6. **Update Directives**: Adds learnings to directive's Self-Annealing Notes
7. **Create Output**: Generates final onboarding guide document

## Error Handling

- Automatic retries with exponential backoff (3 attempts by default)
- Error logging to `.tmp/errors.json`
- Learning collection for directive updates
- Graceful degradation when MCP servers unavailable

## Output

Final outputs are created in `.tmp/{tool}/`:
- `onboarding_guide.md` - Markdown version of the guide
- `summary.json` - Execution summary and results

## Logging

Logs are written to:
- `.tmp/orchestration.log` - Detailed execution logs
- Console output for real-time monitoring
