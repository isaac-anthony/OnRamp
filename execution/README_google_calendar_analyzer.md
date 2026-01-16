# Google Calendar Analyzer

Execution script for analyzing Google Calendar usage, identifying client calls, team meetings, appointment scheduling, and recurring meetings. Summarizes key use cases and provides high-level overview of Calendar's role and scheduling norms.

## Features

- **Calendar Analysis**: Retrieves calendar information and events
- **Event Categorization**: Identifies client calls, team meetings, appointments
- **Recurring Meeting Detection**: Identifies and analyzes recurring meetings
- **Scheduling Norms**: Determines typical durations, common times, patterns
- **Use Case Identification**: Identifies primary use cases
- **Summary Generation**: Creates high-level overview of Calendar usage

## Usage

### Command Line

```bash
# Basic usage (credentials from environment)
echo '{"calendar_id": "primary"}' | python execution/google_calendar_analyzer.py

# With explicit credentials and time range
echo '{"calendar_id": "primary", "days": 90, "GOOGLE_CREDENTIALS_PATH": "path/to/credentials.json"}' | python execution/google_calendar_analyzer.py
```

### With Orchestration

The script is designed to work with the orchestration system:

```python
from orchestration.router import Orchestrator

orchestrator = Orchestrator()
result = orchestrator.orchestrate('google_calendar', {
    'calendar_id': 'primary',
    'days': 90,
    'GOOGLE_CREDENTIALS_PATH': 'path/to/credentials.json'
})
```

### Direct Python

```python
from execution.google_calendar_analyzer import GoogleCalendarAnalyzer

analyzer = GoogleCalendarAnalyzer(
    credentials_path='path/to/credentials.json',
    token_path='path/to/token.json'
)

# Analyze calendar
result = analyzer.analyze_calendar('primary', days=90)
```

## Input Format

JSON input with the following fields:

```json
{
  "calendar_id": "primary",
  "days": 90,
  "GOOGLE_CREDENTIALS_PATH": "path/to/credentials.json",
  "GOOGLE_TOKEN_PATH": "path/to/token.json",
  "mcp_available": false
}
```

- `calendar_id`: Google Calendar ID (e.g., "primary" for primary calendar, or full email address)
- `days`: Number of days to look back for events (default: 90)
- `GOOGLE_CREDENTIALS_PATH`: Path to service account credentials JSON (optional, can use env var)
- `GOOGLE_TOKEN_PATH`: Path to OAuth token JSON (optional, can use env var)
- `mcp_available`: Whether MCP server is available (optional)

## Output Format

```json
{
  "status": "success",
  "calendar": {
    "id": "primary",
    "name": "John Doe",
    "description": "Primary calendar"
  },
  "event_analysis": {
    "total_events": 150,
    "categories": {
      "Client Call": 45,
      "Team Meeting": 60,
      "Appointment": 20,
      "Other": 25
    },
    "recurring_count": 30,
    "client_calls_count": 45,
    "team_meetings_count": 60,
    "appointments_count": 20,
    "external_events_count": 50,
    "common_times": ["9:00", "10:00", "14:00"],
    "common_durations": ["30 min", "60 min", "15 min"],
    "avg_duration_minutes": 45
  },
  "scheduling_norms": {
    "typical_duration": "30 minutes",
    "common_times": ["9:00", "10:00", "14:00"],
    "buffer_time": "Unknown",
    "recurring_patterns": ["Weekly", "Daily"]
  },
  "use_cases": [
    "Client Calls",
    "Team Meetings",
    "Appointment Scheduling",
    "Recurring Meetings"
  ],
  "summary": {
    "calendar_name": "John Doe",
    "total_events": 150,
    "use_cases": ["Client Calls", "Team Meetings", "Appointment Scheduling"],
    "event_counts": {
      "client_calls": 45,
      "team_meetings": 60,
      "appointments": 20,
      "recurring": 30
    },
    "scheduling_norms": {
      "typical_duration": "30 minutes",
      "common_times": ["9:00", "10:00", "14:00"],
      "recurring_patterns": ["Weekly", "Daily"]
    },
    "text_summary": "Google Calendar Overview: John Doe\n\n..."
  }
}
```

## Event Categorization

Events are automatically categorized:

- **Client Call**: Contains keywords like client, customer, prospect, demo, sales call
- **Team Meeting**: Contains keywords like team, standup, sync, meeting, all hands
- **Appointment**: Contains keywords like appointment, booking, schedule, slot
- **Other**: Events that don't match above categories

## Recurring Meeting Detection

The script identifies recurring meetings by:
- Checking for `recurrence` field in event
- Checking for `recurringEventId` field
- Analyzing recurrence patterns (daily, weekly, monthly)

## Scheduling Norms

The script identifies:
- **Typical Duration**: Most common meeting duration (rounded to 15-minute intervals)
- **Common Times**: Most frequent meeting start times
- **Recurring Patterns**: Types of recurring meetings (daily, weekly, monthly)
- **Buffer Time**: Gap between meetings (if analyzable)

## Use Cases

Primary use cases are identified based on event counts:
- **Client Calls**: If client call events are found
- **Team Meetings**: If team meeting events are found
- **Appointment Scheduling**: If appointment events are found
- **Recurring Meetings**: If recurring events are found

## Summary Output

The script generates a concise text summary that includes:
- Total events analyzed
- Primary use cases
- Event counts by category
- Typical meeting duration
- Common meeting times
- Recurring patterns
- Calendar's role description

## Error Handling

The script handles:
- Missing credentials
- Invalid calendar IDs
- Permission errors
- Empty calendars
- API rate limits
- Network errors

Errors are returned in the output with status "error" and error details.

## Storage

Intermediate data is stored in `.tmp/google_calendar/`:
- `calendar_{calendar_id}.json` - Calendar metadata
- `events_{calendar_id}.json` - Event data

## API Requirements

Required Google Calendar API credentials:
- Service account JSON file, OR
- OAuth token JSON file, OR
- `GOOGLE_CREDENTIALS_JSON` environment variable

Required scopes:
- `https://www.googleapis.com/auth/calendar.readonly`

## MCP Integration

The script can work with MCP Google Calendar server if available:
- Checks for MCP server availability
- Falls back to direct API calls if MCP unavailable
- Uses same analysis logic regardless of data source

## Rate Limiting

The script respects Google Calendar API rate limits:
- 1,000,000 queries per day per project
- 100 queries per 100 seconds per user
- Implements proper error handling for rate limits

## Limitations

- Analyzes up to 2,500 events per calendar
- Looks back 90 days by default (configurable)
- Includes future events up to 30 days
- May not capture all recurring event instances
- Buffer time analysis requires additional processing

## Authentication Methods

The script supports multiple authentication methods:

1. **Service Account**: Provide path to service account JSON file
2. **OAuth Token**: Provide path to OAuth token JSON file
3. **Environment Variable**: Set `GOOGLE_CREDENTIALS_JSON` with JSON content
4. **MCP**: Use MCP server if available (no credentials needed)

## Calendar ID Formats

- `"primary"` - Primary calendar for the authenticated user
- `"user@example.com"` - Specific user's calendar
- Full calendar ID from Google Calendar API
