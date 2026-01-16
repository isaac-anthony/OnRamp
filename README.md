# OnRamp - Intelligent Onboarding Automation

OnRamp simplifies employee onboarding for all industries by understanding how companies use software, how specific teams leverage these tools, and curating personalized onboarding guides with company-specific details based on role, team, and responsibilities.

## What OnRamp Does

OnRamp analyzes your company's software usage patterns and creates tailored onboarding guides that help new employees:

- **Understand how your company uses each tool** - Not generic tutorials, but actual usage patterns from your organization
- **Learn team-specific workflows** - See how sales, engineering, marketing, and other teams actually use these tools
- **Get role-appropriate guidance** - Onboarding content tailored to the new employee's specific role and responsibilities
- **Navigate with confidence** - Clear, actionable guides that reflect your company's actual practices

The agent presents this curated information in an easy-to-understand format, showing new employees exactly what they need to know about each platform based on how your company actually uses it.

## How It Works

OnRamp uses a **3-layer architecture** that separates concerns to maximize reliability:

1. **Layer 1: Directives** (`directives/`) - SOPs in Markdown that define what to analyze and how
2. **Layer 2: Orchestration** (`orchestration/`) - Intelligent routing that reads directives, gathers data, and coordinates execution
3. **Layer 3: Execution** (`execution/`) - Deterministic Python scripts that connect to platforms and analyze usage

### Data Collection

OnRamp gathers real usage data through:
- **MCP (Model Context Protocol)** - When available, uses MCP servers for seamless platform integration
- **Direct APIs** - Connects directly to platform APIs (Slack, Trello, SmartSuite, Google Workspace, etc.)
- **Supabase** - Stores and manages onboarding data and company-specific insights

This approach ensures onboarding guides are based on actual company usage, not generic documentation. The agent then displays this information in a clear, organized format that new employees can easily follow.

## Supported Platforms

OnRamp currently supports onboarding for:

- **Slack** - Channel analysis, team communication patterns, sales-relevant channels
- **Trello** - Board structure, pipeline tracking, project management workflows
- **SmartSuite** - Solutions, tables, fields relevant to sales and operations
- **Google Sheets** - Key spreadsheets, data structures, usage patterns
- **Google Calendar** - Meeting types, scheduling norms, appointment patterns
- **Gmail** - Email usage, templates, communication guidelines

## Key Features

- **Role-Based Onboarding** - Content tailored to specific roles (sales, engineering, marketing, etc.)
- **Team-Specific Insights** - Understand how different teams use the same tools differently
- **Sales-Focused Analysis** - Special attention to sales-relevant content and workflows
- **Self-Annealing System** - Learns from errors and continuously improves directives
- **Cloud-Based Deliverables** - Final guides delivered via Google Sheets/Docs for easy access
- **Agent-Presented Information** - The agent displays and presents all onboarding content in an organized, easy-to-follow format

## Architecture Overview

```
OnRamp/
├── directives/          # SOPs in Markdown (Layer 1)
│   ├── onboard_slack.md
│   ├── onboard_trello.md
│   ├── onboard_smartsuite.md
│   └── ...
├── orchestration/       # Intelligent routing (Layer 2)
│   └── router.py        # Main orchestration logic
├── execution/           # Platform analyzers (Layer 3)
│   ├── slack_channel_analyzer.py
│   ├── trello_analyzer.py
│   └── ...
└── .tmp/                # Temporary/intermediate files
```

## Getting Started

1. **Set up environment variables:**
   - Create a `.env` file in the root directory
   - Add your API keys and credentials (see `SETUP_INSTRUCTIONS.md`)

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run onboarding for a platform:**
   ```bash
   python orchestration/router.py slack
   python orchestration/router.py trello
   ```

## How It Analyzes Your Company

For each platform, OnRamp:

1. **Connects** via MCP or direct API
2. **Analyzes** actual usage patterns, structures, and workflows
3. **Identifies** sales-relevant content, team-specific usage, and key features
4. **Summarizes** findings into actionable onboarding guides
5. **Presents** the information through the agent in a clear, organized format
6. **Delivers** personalized content based on role and team

The agent displays all this information, showing new employees exactly what they need to know about each platform, how their team uses it, and what's most relevant to their role.

## Key Principles

- **Check for tools first** - Before writing a script, check `execution/` for existing tools
- **Self-anneal** - When errors occur, fix the script, test it, and update the directive with learnings
- **Update directives** - Directives are living documents that improve over time
- **Deliverables in the cloud** - Final outputs go to Google Sheets, Slides, etc. Local files are only for processing
- **Agent presentation** - All onboarding information is presented and displayed by the agent for easy consumption

## Privacy & Security

- All API keys and credentials are stored locally in `.env` (never committed)
- Intermediate data stored in `.tmp/` (never committed)
- Analysis focuses on structure and patterns, not sensitive content
- Respects platform permissions and privacy settings

## Notes

- All files in `.tmp/` are temporary and can be deleted/regenerated
- Never commit `.env`, `credentials.json`, `token.json`, or `.tmp/` files
- Directives should be preserved and improved over time, not discarded

---

**OnRamp** - Making onboarding personal, relevant, and effective for every new team member. The agent presents everything you need to know, tailored to your role and your company's actual usage.
