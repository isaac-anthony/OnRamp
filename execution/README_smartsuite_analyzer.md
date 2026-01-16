# SmartSuite Analyzer

Execution script for analyzing SmartSuite workspace, gathering solutions, tables, and fields relevant to sales teams. Summarizes usage patterns and provides a high-level overview.

## Features

- **Workspace Analysis**: Retrieves workspace information and structure
- **Solution Discovery**: Lists all solutions and analyzes their purpose
- **Table Analysis**: Examines tables within solutions
- **Field Extraction**: Identifies key fields, especially sales-relevant ones
- **Sales Relevance**: Determines which solutions and tables are most relevant to sales teams
- **Usage Patterns**: Identifies most used solutions and tables
- **Summary Generation**: Creates concise onboarding summary

## Usage

### Command Line

```bash
# Basic usage (credentials from environment)
echo '{}' | python execution/smartsuite_analyzer.py

# With explicit credentials
echo '{"SMARTSUITE_API_KEY": "your_key", "SMARTSUITE_API_TOKEN": "your_token"}' | python execution/smartsuite_analyzer.py
```

### With Orchestration

The script is designed to work with the orchestration system:

```python
from orchestration.router import Orchestrator

orchestrator = Orchestrator()
result = orchestrator.orchestrate('smartsuite', {
    'SMARTSUITE_API_KEY': 'your_key',
    'SMARTSUITE_API_TOKEN': 'your_token'
})
```

### Direct Python

```python
from execution.smartsuite_analyzer import SmartSuiteAnalyzer

analyzer = SmartSuiteAnalyzer(
    api_key='your_api_key',
    api_token='your_api_token'
)

# Analyze workspace
result = analyzer.analyze_workspace()
```

## Input Format

JSON input with the following fields:

```json
{
  "SMARTSUITE_API_KEY": "your_api_key",
  "SMARTSUITE_API_TOKEN": "your_api_token"
}
```

- `SMARTSUITE_API_KEY`: SmartSuite API key (can also be set via environment variable)
- `SMARTSUITE_API_TOKEN`: SmartSuite API token (can also be set via environment variable)

## Output Format

```json
{
  "status": "success",
  "workspace_info": {
    "name": "Company Workspace",
    "id": "workspace_id"
  },
  "total_solutions": 15,
  "analyzed_solutions": 15,
  "sales_solutions": [
    {
      "name": "Sales Pipeline",
      "relevance": "high",
      "table_count": 5,
      "sales_tables": ["Deals", "Opportunities", "Accounts"]
    }
  ],
  "all_solutions": [
    {
      "id": "solution_id",
      "name": "Sales Pipeline",
      "description": "Track sales deals and pipeline",
      "sales_relevance": {
        "relevance": "high",
        "score": 8,
        "matched_keywords": ["sales", "pipeline", "deals"]
      },
      "table_count": 5,
      "analyzed_tables": 5,
      "sales_tables": [
        {
          "name": "Deals",
          "relevance": "high",
          "key_fields": ["Deal Name", "Value", "Stage", "Close Date"]
        }
      ],
      "tables": [
        {
          "id": "table_id",
          "name": "Deals",
          "description": "Sales deals and opportunities",
          "field_count": 25,
          "key_fields": [
            {
              "name": "Deal Name",
              "type": "text",
              "relevance": "high"
            },
            {
              "name": "Value",
              "type": "number",
              "relevance": "high"
            }
          ],
          "sales_relevance": {
            "relevance": "high",
            "score": 6
          },
          "sample_record_count": 10
        }
      ],
      "usage_level": "high",
      "total_records": 500
    }
  ],
  "summary": {
    "workspace_name": "Company Workspace",
    "total_solutions": 15,
    "sales_solutions_count": 3,
    "most_used_solutions": [
      "Sales Pipeline",
      "Customer Management",
      "Project Tracking"
    ],
    "most_used_tables": [
      "Sales Pipeline - Deals",
      "Sales Pipeline - Opportunities"
    ],
    "sales_tables_count": 8,
    "most_common_fields": [
      "Deal Name",
      "Value",
      "Stage",
      "Close Date",
      "Account",
      "Owner"
    ],
    "sales_solutions": [...],
    "text_summary": "SmartSuite Overview for Company Workspace\n\n..."
  }
}
```

## Sales Relevance Scoring

Solutions and tables are scored for sales relevance based on:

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
- crm, forecast, booking, renewal

## Usage Levels

Solutions are categorized by usage:
- **very_high**: > 1000 records
- **high**: 500-1000 records
- **medium**: 100-500 records
- **low**: < 100 records

## Summary Output

The script generates a concise text summary that includes:
- Total solutions analyzed
- Sales-relevant solutions count
- Key sales solutions with their tables
- Most used solutions
- Common key fields
- High-level overview of SmartSuite usage

## Error Handling

The script handles:
- Missing API credentials
- API errors and rate limits
- Empty workspaces or solutions
- Network errors
- Invalid responses

Errors are returned in the output with status "error" and error details.

## Storage

Intermediate data is stored in `.tmp/smartsuite/`:
- `workspace_info.json` - Workspace metadata
- `solutions.json` - All solutions data
- `full_analysis.json` - Complete analysis results

## API Requirements

Required SmartSuite API credentials:
- `SMARTSUITE_API_KEY` - API key from SmartSuite
- `SMARTSUITE_API_TOKEN` - API token from SmartSuite

## MCP Integration

The script can work with MCP SmartSuite server if available:
- Checks for MCP server availability
- Falls back to direct API calls if MCP unavailable
- Uses same analysis logic regardless of data source

## Rate Limiting

The script respects SmartSuite API rate limits:
- Implements proper error handling for rate limits
- Limits analysis to first 20 solutions and 10 tables per solution
- Samples records (limit 100) to estimate usage

## Limitations

- Analyzes up to 20 solutions (to avoid timeout)
- Analyzes up to 10 tables per solution
- Samples up to 100 records per table
- Analyzes up to 20 fields per table
- Focuses on sales-relevant content
