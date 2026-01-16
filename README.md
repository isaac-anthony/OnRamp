# OnRamp - 3-Layer Agent Architecture

A reliable system for AI agents that separates concerns across three layers to maximize reliability and minimize error compounding.

## Architecture Overview

This project implements a 3-layer architecture that separates probabilistic AI decision-making from deterministic business logic:

1. **Layer 1: Directives** (`directives/`) - SOPs in Markdown that define what to do
2. **Layer 2: Orchestration** - AI agent that reads directives and makes intelligent routing decisions
3. **Layer 3: Execution** (`execution/`) - Deterministic Python scripts that do the actual work

## Directory Structure

```
OnRamp/
├── directives/          # SOPs in Markdown (Layer 1)
├── execution/           # Python scripts (Layer 3)
├── .tmp/                # Temporary/intermediate files (never committed)
├── .env                 # Environment variables and API keys (never committed)
├── credentials.json     # Google OAuth credentials (never committed)
├── token.json           # Google OAuth token (never committed)
├── AGENTS.MD            # Agent instructions (mirrored)
├── CLAUDE.md            # Agent instructions (mirrored)
└── GEMINI.md            # Agent instructions (mirrored)
```

## Getting Started

1. **Set up environment variables:**
   - Create a `.env` file in the root directory
   - Add your API keys and configuration values

2. **Set up Google OAuth (if needed):**
   - Place `credentials.json` in the root directory
   - The `token.json` will be generated automatically on first use

3. **Add directives:**
   - Create Markdown files in `directives/` that describe the tasks to be performed
   - Each directive should define goals, inputs, tools/scripts to use, outputs, and edge cases

4. **Add execution scripts:**
   - Create Python scripts in `execution/` that perform deterministic operations
   - These scripts handle API calls, data processing, file operations, etc.

## Key Principles

- **Check for tools first**: Before writing a script, check `execution/` for existing tools
- **Self-anneal**: When errors occur, fix the script, test it, and update the directive with learnings
- **Update directives**: Directives are living documents that improve over time
- **Deliverables in the cloud**: Final outputs go to Google Sheets, Slides, etc. Local files are only for processing

## How It Works

The AI agent (Layer 2) reads directives from `directives/`, understands the task, and calls appropriate execution scripts from `execution/`. When errors occur, the system self-anneals by:
1. Fixing the issue
2. Updating the tool
3. Testing the tool
4. Updating the directive with new learnings
5. Making the system stronger

This approach prevents error compounding (90% accuracy per step = 59% success over 5 steps) by pushing complexity into deterministic code.

## Notes

- All files in `.tmp/` are temporary and can be deleted/regenerated
- Never commit `.env`, `credentials.json`, `token.json`, or `.tmp/` files
- Directives should be preserved and improved over time, not discarded
