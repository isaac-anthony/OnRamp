# Trello Analyzer

Execution script for analyzing Trello boards, retrieving lists and cards relevant to sales teams, and summarizing how Trello is used (e.g., tracking pipelines).

## Features

- **Board Analysis**: Retrieves board information and structure
- **List Analysis**: Examines lists within boards and infers their purpose
- **Card Analysis**: Analyzes cards to identify sales-relevant content
- **Sales Relevance**: Determines which boards and lists are most relevant to sales teams
- **Use Case Detection**: Identifies primary use cases (pipeline tracking, project management, etc.)
- **Overview Generation**: Creates high-level summary of Trello usage

## Usage

### Command Line

```bash
# Single board analysis
echo '{"board_ids": ["board_id_here"], "TRELLO_API_KEY": "key", "TRELLO_API_TOKEN": "token"}' | python execution/trello_analyzer.py

# Multiple boards
echo '{"board_ids": ["board1", "board2"], "TRELLO_API_KEY": "key", "TRELLO_API_TOKEN": "token"}' | python execution/trello_analyzer.py
```

### With Orchestration

The script is designed to work with the orchestration system:

```python
from orchestration.router import Orchestrator

orchestrator = Orchestrator()
result = orchestrator.orchestrate('trello', {
    'board_ids': ['board_id_1', 'board_id_2'],
    'TRELLO_API_KEY': 'your_key',
    'TRELLO_API_TOKEN': 'your_token'
})
```

### Direct Python

```python
from execution.trello_analyzer import TrelloAnalyzer

analyzer = TrelloAnalyzer(
    api_key='your_api_key',
    api_token='your_api_token'
)

# Analyze single board
result = analyzer.analyze_board('board_id')

# Analyze multiple boards
result = analyzer.analyze_multiple_boards(['board1', 'board2'])
```

## Input Format

JSON input with the following fields:

```json
{
  "board_ids": ["board_id_1", "board_id_2"],
  "TRELLO_API_KEY": "your_api_key",
  "TRELLO_API_TOKEN": "your_api_token",
  "mcp_available": false
}
```

- `board_ids`: List of Trello board IDs (or single string for one board)
- `TRELLO_API_KEY`: Trello API key (can also be set via environment variable)
- `TRELLO_API_TOKEN`: Trello API token (can also be set via environment variable)
- `mcp_available`: Whether MCP server is available (optional)

## Output Format

### Single Board Analysis

```json
{
  "status": "success",
  "board": {
    "id": "board_id",
    "name": "Sales Pipeline",
    "description": "Track sales deals and opportunities",
    "url": "https://trello.com/b/...",
    "last_activity": "2024-01-15T10:30:00Z"
  },
  "sales_relevance": {
    "relevance": "high",
    "score": 8,
    "matched_keywords": ["sales", "pipeline", "deals"]
  },
  "use_case": "Sales Pipeline Tracking",
  "list_count": 6,
  "total_cards": 150,
  "activity_level": "high",
  "sales_lists": [
    {
      "name": "Leads",
      "purpose": "Lead Qualification",
      "relevance": "high",
      "card_count": 25,
      "sales_cards_count": 20
    }
  ],
  "lists": [
    {
      "id": "list_id",
      "name": "Leads",
      "card_count": 25,
      "sales_relevance": {
        "relevance": "high",
        "score": 6
      },
      "sales_cards_count": 20,
      "sales_cards": [
        {
          "name": "Acme Corp - Q1 Deal",
          "relevance": "high",
          "has_due_date": true,
          "label_count": 2,
          "member_count": 1
        }
      ],
      "purpose": "Lead Qualification"
    }
  ]
}
```

### Multiple Board Analysis

```json
{
  "status": "success",
  "boards_analyzed": 5,
  "sales_boards": [
    {
      "board_id": "board_id",
      "name": "Sales Pipeline",
      "use_case": "Sales Pipeline Tracking",
      "relevance": "high",
      "list_count": 6,
      "total_cards": 150,
      "sales_lists": ["Leads", "Proposals", "Closed Won"]
    }
  ],
  "all_boards": [...],
  "overview": {
    "total_boards": 5,
    "sales_boards_count": 2,
    "most_common_use_cases": [
      "Sales Pipeline Tracking",
      "Project Management",
      "Task Management"
    ],
    "key_boards": [
      {
        "name": "Sales Pipeline",
        "use_case": "Sales Pipeline Tracking",
        "activity": "high",
        "sales_relevance": "high",
        "list_count": 6,
        "total_cards": 150
      }
    ],
    "text_summary": "Trello Usage Overview\n\n..."
  }
}
```

## Sales Relevance Scoring

Boards and lists are scored for sales relevance based on:

- **Name keywords** (2 points per match)
- **Description keywords** (2 points per match)

Relevance levels:
- **high**: Score ≥ 6
- **medium**: Score 3-5
- **low**: Score 1-2
- **none**: Score < 1

## Sales Keywords

The script identifies sales-relevant items using these keywords:
- sales, revenue, deals, accounts, clients, customers
- pipeline, leads, prospects, opportunities
- quotes, invoices, contracts
- demo, meeting, call, close
- territory, account manager, account executive, sdr, bdr
- crm, forecast, booking, renewal, proposal

## List Purpose Inference

Lists are automatically categorized by purpose:
- **Lead Qualification**: Leads, prospects, discovery
- **Proposal & Negotiation**: Proposals, quotes, negotiation
- **Deal Closure**: Close, won, lost, deals
- **Lead Nurturing**: Follow-up, nurture
- **Demos & Meetings**: Demo, presentation, meeting
- **Task Backlog**: Todo, backlog
- **In Progress**: Progress, working
- **Completed**: Done, complete, finished
- **Blocked/Waiting**: Blocked, stuck, waiting
- **General**: Other purposes

## Use Case Detection

Boards are categorized by primary use case:
- **Sales Pipeline Tracking**: Pipeline, deals, sales stages
- **Project Management**: Projects, sprints, milestones
- **Task Management**: Tasks, todos, kanban
- **General Workflow**: Other workflows

## Activity Levels

Boards are categorized by activity:
- **very_high**: > 500 cards
- **high**: 200-500 cards
- **medium**: 50-200 cards
- **low**: < 50 cards

## Summary Output

The script generates a concise text summary that includes:
- Total boards analyzed
- Sales-relevant boards count
- Key sales boards with their use cases
- Most common use cases
- High-level overview of Trello usage

## Error Handling

The script handles:
- Missing API credentials
- Invalid board IDs
- API rate limits (Trello: 300 requests per 10 seconds)
- Network errors
- Empty boards or lists

Errors are returned in the output with status "error" and error details.

## Storage

Intermediate data is stored in `.tmp/trello/`:
- `board_{board_id}.json` - Board data per board
- `full_analysis.json` - Complete analysis results

## API Requirements

Required Trello API credentials:
- `TRELLO_API_KEY` - API key from Trello
- `TRELLO_API_TOKEN` - API token from Trello

## MCP Integration

The script can work with MCP Trello server if available:
- Checks for MCP server availability
- Falls back to direct API calls if MCP unavailable
- Uses same analysis logic regardless of data source

## Rate Limiting

The script respects Trello API rate limits:
- Tier 2 methods: 300 requests per 10 seconds per API key
- Limits analysis to first 50 cards per list
- Handles rate limit errors gracefully

## Limitations

- Analyzes up to 50 cards per list (to avoid timeout)
- Focuses on open lists and cards
- Samples cards to estimate sales relevance
- May not capture all historical data
