# Google Sheets Analyzer

Execution script for analyzing Google Sheets, identifying key sheets relevant to sales or onboarding, and summarizing their purpose (tracking data, client info, timelines).

## Features

- **Spreadsheet Analysis**: Retrieves spreadsheet information and structure
- **Sheet Analysis**: Examines individual sheets (tabs) within spreadsheets
- **Structure Detection**: Identifies headers, data types, and column structure
- **Purpose Inference**: Automatically determines sheet purpose (pipeline, client info, timeline, etc.)
- **Sales Relevance**: Identifies which sheets are most relevant to sales teams
- **Key Fields**: Extracts sales-relevant fields from sheets
- **Summary Generation**: Creates high-level overview of Sheets usage

## Usage

### Command Line

```bash
# Basic usage (credentials from environment)
echo '{"spreadsheet_id": "spreadsheet_id_here"}' | python execution/google_sheets_analyzer.py

# With explicit credentials
echo '{"spreadsheet_id": "spreadsheet_id", "GOOGLE_CREDENTIALS_PATH": "path/to/credentials.json"}' | python execution/google_sheets_analyzer.py
```

### With Orchestration

The script is designed to work with the orchestration system:

```python
from orchestration.router import Orchestrator

orchestrator = Orchestrator()
result = orchestrator.orchestrate('google_sheets', {
    'spreadsheet_id': 'spreadsheet_id_here',
    'GOOGLE_CREDENTIALS_PATH': 'path/to/credentials.json'
})
```

### Direct Python

```python
from execution.google_sheets_analyzer import GoogleSheetsAnalyzer

analyzer = GoogleSheetsAnalyzer(
    credentials_path='path/to/credentials.json',
    token_path='path/to/token.json'
)

# Analyze spreadsheet
result = analyzer.analyze_spreadsheet('spreadsheet_id')
```

## Input Format

JSON input with the following fields:

```json
{
  "spreadsheet_id": "spreadsheet_id_here",
  "GOOGLE_CREDENTIALS_PATH": "path/to/credentials.json",
  "GOOGLE_TOKEN_PATH": "path/to/token.json",
  "mcp_available": false
}
```

- `spreadsheet_id`: Google Sheets spreadsheet ID (required)
- `GOOGLE_CREDENTIALS_PATH`: Path to service account credentials JSON (optional, can use env var)
- `GOOGLE_TOKEN_PATH`: Path to OAuth token JSON (optional, can use env var)
- `mcp_available`: Whether MCP server is available (optional)

## Output Format

```json
{
  "status": "success",
  "spreadsheet": {
    "id": "spreadsheet_id",
    "title": "Sales Pipeline 2024",
    "sheet_count": 5
  },
  "total_sheets": 5,
  "analyzed_sheets": 5,
  "sales_sheets": [
    {
      "name": "Deals Pipeline",
      "purpose": "Sales Pipeline Tracking",
      "relevance": "high",
      "row_count": 250,
      "key_fields": ["Deal Name", "Value", "Stage", "Close Date"]
    }
  ],
  "all_sheets": [
    {
      "status": "success",
      "name": "Deals Pipeline",
      "sales_relevance": {
        "relevance": "high",
        "score": 8,
        "matched_keywords": ["sales", "pipeline", "deals"]
      },
      "purpose": "Sales Pipeline Tracking",
      "row_count": 250,
      "column_count": 12,
      "has_headers": true,
      "headers": ["Deal Name", "Account", "Value", "Stage", "Close Date", ...],
      "key_fields": [
        {
          "name": "Deal Name",
          "relevance": "high"
        },
        {
          "name": "Value",
          "relevance": "high"
        }
      ],
      "usage_level": "high"
    }
  ],
  "summary": {
    "spreadsheet_title": "Sales Pipeline 2024",
    "total_sheets": 5,
    "sales_sheets_count": 2,
    "most_used_sheets": ["Deals Pipeline", "Client Info", "Revenue Forecast"],
    "most_common_purposes": [
      "Sales Pipeline Tracking",
      "Client Information",
      "Revenue Tracking"
    ],
    "key_sheets": [
      {
        "name": "Deals Pipeline",
        "purpose": "Sales Pipeline Tracking",
        "relevance": "high",
        "usage": "high",
        "row_count": 250,
        "key_fields": ["Deal Name", "Value", "Stage"]
      }
    ],
    "text_summary": "Google Sheets Overview: Sales Pipeline 2024\n\n..."
  }
}
```

## Sales Relevance Scoring

Sheets are scored for sales relevance based on:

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
- crm, forecast, booking, renewal, onboard, onboarding

## Purpose Inference

Sheets are automatically categorized by purpose:
- **Sales Pipeline Tracking**: Pipeline, deals, opportunities, stages
- **Client Information**: Clients, customers, accounts, contacts
- **Project Timeline**: Timeline, project, task, milestone, gantt
- **Revenue Tracking**: Revenue, sales, forecast, quota
- **Onboarding Tracking**: Onboard, onboarding, new hire, employee
- **Reporting & Analytics**: Report, dashboard, analytics, KPI
- **Data Collection**: Form, survey, input, collection
- **Time-based Data**: Date/time columns with numeric data
- **General Data**: Other purposes

## Usage Levels

Sheets are categorized by usage:
- **very_high**: > 1000 rows
- **high**: 500-1000 rows
- **medium**: 100-500 rows
- **low**: < 100 rows

## Summary Output

The script generates a concise text summary that includes:
- Total sheets analyzed
- Sales-relevant sheets count
- Key sales sheets with their purposes
- Most used sheets
- Most common purposes
- High-level overview of Sheets usage

## Error Handling

The script handles:
- Missing credentials
- Invalid spreadsheet IDs
- Permission errors
- Empty sheets
- API rate limits
- Network errors

Errors are returned in the output with status "error" and error details.

## Storage

Intermediate data is stored in `.tmp/google_sheets/`:
- `spreadsheet_{spreadsheet_id}.json` - Spreadsheet metadata
- `analysis_{spreadsheet_id}.json` - Complete analysis results

## API Requirements

Required Google Sheets API credentials:
- Service account JSON file, OR
- OAuth token JSON file, OR
- `GOOGLE_CREDENTIALS_JSON` environment variable

Required scopes:
- `https://www.googleapis.com/auth/spreadsheets.readonly`

## MCP Integration

The script can work with MCP Google Sheets server if available:
- Checks for MCP server availability
- Falls back to direct API calls if MCP unavailable
- Uses same analysis logic regardless of data source

## Rate Limiting

The script respects Google Sheets API rate limits:
- 300 requests per 100 seconds per user
- Implements proper error handling for rate limits
- Samples data (first 20 rows) to understand structure

## Limitations

- Analyzes first 20 rows to understand structure
- Analyzes first 20 columns
- Samples up to 20 rows for data type detection
- Focuses on sales-relevant content
- Requires read access to spreadsheet

## Authentication Methods

The script supports multiple authentication methods:

1. **Service Account**: Provide path to service account JSON file
2. **OAuth Token**: Provide path to OAuth token JSON file
3. **Environment Variable**: Set `GOOGLE_CREDENTIALS_JSON` with JSON content
4. **MCP**: Use MCP server if available (no credentials needed)
