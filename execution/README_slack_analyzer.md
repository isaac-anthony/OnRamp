# Slack Channel Analyzer

Execution script for analyzing Slack channels, retrieving messages, summarizing themes, and identifying sales-relevant channels.

## Features

- **Channel Analysis**: Retrieves channel information and recent messages
- **Theme Extraction**: Identifies main themes and topics from messages
- **Sales Relevance**: Determines which channels are most relevant to sales teams
- **Multi-Channel Analysis**: Analyzes multiple channels and generates overview
- **Activity Levels**: Categorizes channels by activity level

## Usage

### Command Line

```bash
# Single channel analysis
echo '{"channel_ids": ["C1234567890"], "days": 30}' | python execution/slack_channel_analyzer.py

# Multiple channels
echo '{"channel_ids": ["C1234567890", "C0987654321"], "days": 30}' | python execution/slack_channel_analyzer.py
```

### With Orchestration

The script is designed to work with the orchestration system:

```python
from orchestration.router import Orchestrator

orchestrator = Orchestrator()
result = orchestrator.orchestrate('slack', {
    'channel_ids': ['C1234567890', 'C0987654321'],
    'days': 30
})
```

### Direct Python

```python
from execution.slack_channel_analyzer import SlackChannelAnalyzer

analyzer = SlackChannelAnalyzer(api_token='xoxb-your-token')

# Analyze single channel
result = analyzer.analyze_channel('C1234567890', days=30)

# Analyze multiple channels
result = analyzer.analyze_multiple_channels(
    ['C1234567890', 'C0987654321'],
    days=30
)
```

## Input Format

JSON input with the following fields:

```json
{
  "channel_ids": ["C1234567890", "C0987654321"],
  "days": 30,
  "SLACK_API_TOKEN": "xoxb-your-token"
}
```

- `channel_ids`: List of Slack channel IDs (or single string for one channel)
- `days`: Number of days to look back for messages (default: 30)
- `SLACK_API_TOKEN`: Slack API token (can also be set via environment variable)

## Output Format

### Single Channel Analysis

```json
{
  "status": "success",
  "channel": {
    "id": "C1234567890",
    "name": "sales-team",
    "purpose": "Sales team coordination",
    "topic": "Deals and pipeline",
    "member_count": 25,
    "is_private": false
  },
  "analysis": {
    "themes": {
      "themes": ["Sales & Deals", "Team Coordination"],
      "message_count": 450,
      "common_topics": ["deal", "customer", "meeting"],
      "activity_level": "high",
      "theme_scores": {
        "Sales & Deals": 120,
        "Team Coordination": 45
      }
    },
    "sales_relevance": {
      "relevance": "high",
      "score": 15,
      "indicators": [
        "Channel name contains 'sales'",
        "Messages contain sales-related themes"
      ]
    }
  },
  "message_count": 450
}
```

### Multiple Channel Analysis

```json
{
  "status": "success",
  "channels_analyzed": 5,
  "sales_channels": [
    {
      "channel_id": "C1234567890",
      "name": "sales-team",
      "relevance": "high",
      "score": 15,
      "themes": ["Sales & Deals", "Team Coordination"],
      "purpose": "Sales team coordination"
    }
  ],
  "all_channels": [...],
  "overview": {
    "total_channels_analyzed": 5,
    "public_channels": 4,
    "private_channels": 1,
    "sales_relevant_channels": 2,
    "key_channels": [
      {
        "name": "sales-team",
        "purpose": "Sales team coordination",
        "activity": "high",
        "sales_relevance": "high",
        "primary_themes": ["Sales & Deals", "Team Coordination"]
      }
    ],
    "common_themes": ["Sales & Deals", "Team Coordination", "Product Updates"],
    "slack_usage_summary": "Slack is used across 5 analyzed channels. 2 channels are identified as sales-relevant..."
  }
}
```

## Sales Relevance Scoring

Channels are scored for sales relevance based on:

- **Channel name** (3 points per keyword match)
- **Channel description/purpose** (2 points per keyword match)
- **Message themes** (weighted by frequency)
- **Activity level** (1 point for high activity)

Relevance levels:
- **high**: Score ≥ 10
- **medium**: Score 5-9
- **low**: Score 2-4
- **none**: Score < 2

## Sales Keywords

The script identifies sales-relevant channels using these keywords:
- sales, revenue, deals, accounts, clients, customers
- pipeline, leads, prospects, opportunities
- quotes, invoices, contracts
- demo, meeting, call, close
- territory, account manager, account executive, sdr, bdr

## Theme Categories

Messages are analyzed and categorized into themes:
- Sales & Deals
- Customer Support
- Product Updates
- Team Coordination
- Questions & Discussions
- Announcements

## Activity Levels

- **very_high**: > 500 messages in timeframe
- **high**: 200-500 messages
- **medium**: 50-200 messages
- **low**: < 50 messages

## Error Handling

The script handles:
- Missing API tokens
- Invalid channel IDs
- API rate limits (with retry logic)
- Network errors
- Empty channels

Errors are returned in the output with status "error" and error details.

## Storage

Intermediate data is stored in `.tmp/slack/`:
- `messages_{channel_id}.json` - Raw message data per channel

## API Requirements

Required Slack API scopes:
- `channels:read` - Read public channels
- `groups:read` - Read private channels (if needed)
- `channels:history` - Read channel message history
- `groups:history` - Read private channel history (if needed)

## Rate Limiting

The script respects Slack API rate limits:
- Tier 2 methods: 1 request per second
- Automatic pagination for large message sets
- Handles rate limit errors gracefully
