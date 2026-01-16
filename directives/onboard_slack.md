# Onboard New Employee to Slack Workspace

## Goal
Create a comprehensive Slack onboarding guide for a new employee by analyzing existing public and sales-related channels. The output should help the new employee understand the workspace structure, key channels, communication patterns, and how to effectively use Slack.

## Inputs
- Slack workspace name or identifier
- Slack API token (from `.env` as `SLACK_API_TOKEN`)
- New employee's name and role (optional, for personalization)
- Focus areas: public channels and sales-related channels

## Tools/Scripts to Use
- `execution/slack_api_client.py` - For Slack API interactions (list channels, fetch messages)
- `execution/scrape_tool.py` - For any web scraping if needed (backup method)
- Google Sheets API (if available) - For creating the onboarding document as a deliverable

## Process

### Step 1: Authenticate and Discover Channels
1. Authenticate with Slack API using `SLACK_API_TOKEN` from `.env`
2. List all public channels in the workspace
3. Filter channels to identify:
   - All public channels
   - Sales-related channels (keywords: "sales", "revenue", "deals", "accounts", "clients", "customers", "pipeline", "leads", "prospects")
4. Store channel list with metadata (name, purpose, member count, creation date)

### Step 2: Scrape Channel Content
For each identified channel:
1. Fetch recent messages (last 30-90 days, or configurable timeframe)
2. Extract message content, timestamps, and authors
3. Store raw data in `.tmp/slack_channels/{channel_name}/messages.json`
4. Handle rate limits: Slack API allows 1 request per second for tier 2 methods
   - Implement exponential backoff retry logic
   - Batch requests where possible

### Step 3: Analyze and Summarize
For each channel:
1. Analyze message content to identify:
   - High-level themes and topics discussed
   - Common questions or pain points
   - Communication patterns (frequency, tone, formality)
   - Key contributors and subject matter experts
   - Types of information shared (announcements, questions, updates, etc.)
2. Generate a concise summary (2-3 sentences) of what the channel is used for
3. Identify the channel's primary purpose and value proposition

### Step 4: Create Onboarding Document
Generate a comprehensive onboarding document that includes:

#### A. Summary of Slack
- Brief overview of Slack as a communication tool
- How this workspace uses Slack (communication style, expectations)
- General workspace culture and norms observed from channel analysis

#### B. Essential Channels List
For each relevant channel, provide:
- Channel name (with # prefix)
- Purpose: What the channel is used for (based on analysis)
- When to use it: Specific scenarios or types of communication
- Who's in it: Brief note on membership (if relevant)
- Key topics: High-level themes identified from analysis

#### C. Channel Usage Guide
Organize channels by category:
- **Must-join channels**: Critical for daily work
- **Sales channels**: Sales-specific channels and their purposes
- **Public channels**: Other important public channels
- **Optional channels**: Nice-to-have based on role/interests

For each channel category, include:
- Why it matters
- What to expect
- How to participate effectively

#### D. How to Use Slack Guide
Brief, practical guide covering:
- Basic Slack navigation and features
- How to join/leave channels
- How to search for information
- How to post effectively (formatting, threads, mentions)
- When to use DMs vs channels
- How to set notifications appropriately
- Workspace-specific conventions (e.g., reaction usage, thread etiquette)

### Step 5: Deliver Output
Create the final deliverable:
- **Primary format**: Google Sheet or Google Doc (cloud-based, accessible to user)
- **Backup format**: Save markdown version in `.tmp/slack_onboarding_guide.md`
- Include all sections from Step 4
- Format should be clear, scannable, and actionable

## Outputs

### Primary Deliverable
- **Google Sheet/Doc**: "Slack Onboarding Guide - [Employee Name/Date]"
  - Contains all sections: Summary, Channel List, Usage Guide, How-to Guide
  - Formatted for easy reading and reference
  - Shareable link provided to user

### Intermediate Files (in `.tmp/`)
- `slack_channels/{channel_name}/messages.json` - Raw message data per channel
- `slack_channels/channel_list.json` - Metadata for all analyzed channels
- `slack_channels/analysis_summary.json` - Analysis results per channel
- `slack_onboarding_guide.md` - Markdown version of the guide

## Edge Cases

### API and Rate Limiting
- **Rate limit hit**: Implement exponential backoff (1s, 2s, 4s, 8s delays)
- **Token expiration**: Log error, prompt user to refresh token
- **Insufficient permissions**: Identify which channels are inaccessible, note in output
- **Private channels**: Skip private channels unless explicitly requested (they require different permissions)

### Data Quality
- **Empty channels**: Note in output, still include in channel list with "newly created" or "low activity" note
- **Very active channels**: Sample messages (e.g., every Nth message) if channel has >10,000 messages in timeframe
- **Deleted messages**: Handle gracefully, don't break on missing message data
- **File attachments**: Note presence but don't analyze content (would require additional API calls)

### Analysis Challenges
- **Ambiguous channel purpose**: Use channel description, recent messages, and member list to infer
- **Multiple purposes**: List all identified purposes, prioritize most common
- **No clear themes**: Note as "general discussion" or "mixed topics"

### Output Formatting
- **Long channel lists**: Organize by category, use clear headings
- **Complex themes**: Summarize to 2-3 key points, avoid overwhelming detail
- **Missing data**: Clearly indicate when information is unavailable

## Success Criteria
- Onboarding guide is comprehensive yet concise (readable in 10-15 minutes)
- All public and sales-related channels are identified and analyzed
- Channel purposes are accurately described based on actual usage
- Guide is actionable - new employee knows which channels to join and how to use them
- Output is accessible (cloud-based deliverable)

## Notes

### Slack API Constraints
- Rate limit: 1 request per second for tier 2 methods (conversations.history, conversations.list)
- Message history: Free workspaces have limited message history (10,000 most recent)
- Pagination: Use cursor-based pagination for channels and messages
- Required scopes: `channels:read`, `channels:history`, `groups:read`, `groups:history` (for private channels if needed)

### Analysis Approach
- Focus on high-level themes, not individual messages
- Look for patterns: recurring topics, common questions, announcement types
- Consider message frequency and recency when determining channel importance
- Use channel descriptions and topics as additional context

### Privacy and Security
- Only analyze public channels unless explicitly authorized for private channels
- Don't store or share individual message content in final deliverable
- Aggregate and anonymize data in summaries
- Respect workspace privacy policies

## Self-Annealing Notes
- If API rate limits are consistently hit, consider implementing batch processing or caching
- If analysis misses important channels, update filtering logic to include additional keywords
- If output format doesn't work well, adjust template based on user feedback
- Document any workspace-specific patterns discovered for future onboarding tasks
