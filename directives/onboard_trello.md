# Onboard New Employee to Trello Workspace

## Goal
Create a comprehensive Trello onboarding guide for a new employee by analyzing board usage patterns, key boards, lists, cards, and workflows. The output should help the new employee understand how the company uses Trello, which boards are most important, their structure, and how to navigate and use Trello effectively.

## Inputs
- Trello workspace identifier or organization name
- Trello API credentials (from `.env` as `TRELLO_API_KEY` and `TRELLO_API_TOKEN` or via MCP server)
- New employee's name and role (optional, for personalization)
- Focus areas: pipeline tracking, project management, task assignments, and other key use cases

## Tools/Scripts to Use
- MCP Trello server (if available) - For API interactions via MCP protocol
- `execution/trello_api_client.py` - For direct Trello API interactions
- Google Sheets API (if available) - For creating the onboarding document as a deliverable

## Process

### Step 1: Authenticate and Discover Boards
1. Authenticate with Trello API using API key and token from `.env` or via MCP server
2. List all boards accessible to the workspace:
   - Organization boards
   - Team boards
   - Public boards
   - Private boards (if accessible)
3. Fetch board metadata for each board:
   - Board name, ID, and description
   - Board visibility (public, private, organization)
   - Board members and their roles
   - Board settings and preferences
   - Last activity date
4. Store board metadata in `.tmp/trello/board_list.json`

### Step 2: Analyze Key Boards
For each identified board (prioritizing pipeline, project management, and task-related):

1. **Fetch Board Structure:**
   - List all lists (columns) within the board
   - For each list, identify:
     - List name and position
     - List purpose (infer from name and card patterns)
     - Number of cards in list
     - List settings (archived, closed status)
   - Board labels and their meanings
   - Board members and their activity levels

2. **Analyze Cards:**
   - Sample cards from each list (or all cards if board is small)
   - For each card, identify:
     - Card name and description
     - Card labels and their purposes
     - Card members (assignees)
     - Card due dates and completion patterns
     - Card checklists and their purposes
     - Card attachments and links
     - Card comments and activity
     - Card position and movement patterns

3. **Identify Workflow Patterns:**
   - How cards move through lists (workflow stages)
   - Pipeline stages (if sales/pipeline board)
   - Project phases (if project management board)
   - Task status progression
   - Completion and archiving patterns

4. **Document Key Features:**
   - Power-Ups or integrations used
   - Automation rules (Butler, Zapier, etc.)
   - Custom fields or card properties
   - Templates or card structures
   - Reporting or analytics features

5. Store detailed analysis in `.tmp/trello/boards/{board_name}/`

### Step 3: Categorize by Use Case
Based on analysis, categorize boards:

1. **Pipeline Tracking Boards:**
   - Sales pipeline management
   - Deal stages and progression
   - Opportunity tracking
   - Lead management
   - Revenue forecasting

2. **Project Management Boards:**
   - Project planning and execution
   - Sprint or iteration management
   - Milestone tracking
   - Resource allocation
   - Project status dashboards

3. **Task Assignment Boards:**
   - Team task management
   - Individual task tracking
   - To-do lists and priorities
   - Assignment and delegation
   - Task completion tracking

4. **Other Key Use Cases:**
   - Content planning and editorial calendars
   - Bug tracking and issue management
   - Customer support ticket management
   - Marketing campaign tracking
   - Team coordination and communication

### Step 4: Identify Most Important Boards
Prioritize boards for onboarding based on:
- Activity level (recent card movements, updates)
- Number of members (indicates importance)
- Board complexity and card volume
- Role relevance (if employee role provided)
- Integration with other tools or processes

### Step 5: Summarize Trello's Role
Based on analysis, determine:
1. Primary use cases:
   - Pipeline tracking and sales management
   - Project management and planning
   - Task assignment and tracking
   - Team coordination
   - Workflow automation
2. Trello's role in company workflows:
   - How it integrates with other tools
   - When Trello is preferred vs other tools
   - Key business functions supported
3. Workflow culture:
   - How work is organized and tracked
   - Collaboration patterns
   - Update and maintenance practices
   - Automation and efficiency practices

### Step 6: Create Onboarding Document
Generate a comprehensive onboarding document that includes:

#### A. Overview of Trello's Role
- How the company uses Trello
- Primary use cases identified (pipeline tracking, project management, task assignments, etc.)
- Trello's place in the workflow management ecosystem
- When to use Trello vs other tools (Jira, Asana, spreadsheets, etc.)
- Collaboration and workflow culture

#### B. Key Boards the Onboardee Will Interact With
For each important board, provide:

**Board Name and Purpose:**
- What this board is used for
- Who uses it and when
- How often it's updated
- Board visibility and access

**Board Structure:**
- Lists (columns) and their purposes
  - List names and what they represent
  - How cards flow through lists
  - Typical workflow stages
- Labels and their meanings
  - Color coding system
  - Label purposes and when to use them
- Key members and their roles

**Key Cards and Patterns:**
- Types of cards typically found on this board
- Common card structures and templates
- Important card properties (due dates, members, labels)
- Checklists and their purposes
- Attachments and links commonly used

**How to Use This Board:**
- When to access this board
- How to create new cards
- How to move cards through lists
- How to assign cards to team members
- What information to include in cards
- When to archive or close cards
- Common workflows or processes

Organize by priority:
- **Must-know boards**: Critical for daily work
- **Pipeline boards**: Sales and pipeline tracking boards
- **Project boards**: Project management boards
- **Task boards**: Task assignment and tracking boards
- **Reference boards**: Important but less frequently used
- **Supporting boards**: Nice-to-know based on role

#### C. Key Lists and Cards Summary
Provide overview of common patterns:

**Pipeline Board Example:**
- Typical lists (Leads, Qualified, Proposal, Negotiation, Closed Won, Closed Lost, etc.)
- How deals progress through stages
- Important card properties (deal value, close date, owner)
- Label meanings (hot lead, high priority, etc.)

**Project Management Board Example:**
- Typical lists (Backlog, To Do, In Progress, Review, Done, etc.)
- How tasks move through project phases
- Sprint or iteration structure (if applicable)
- Milestone tracking approach

**Task Assignment Board Example:**
- Typical lists (New Tasks, Assigned, In Progress, Blocked, Completed, etc.)
- How tasks are assigned and tracked
- Priority and urgency indicators
- Status tracking approach

**Common Card Patterns:**
- Standard card structure (title, description, checklist, attachments)
- When to use labels vs lists
- How to use due dates effectively
- Member assignment practices
- Comment and activity tracking

#### D. Tips on Navigating Trello Effectively
Practical navigation and usage guide:

**Basic Navigation:**
- How to find and access boards
- Understanding the Trello interface
- Navigating between boards
- Using search functionality
- Board and card filtering

**Understanding Board Structure:**
- How to read lists and their purposes
- Understanding card positions and movement
- Reading labels and color coding
- Understanding member assignments
- Interpreting due dates and completion status

**Working with Cards:**
- How to create new cards
- Adding descriptions and details
- Using checklists effectively
- Adding attachments and links
- Assigning members to cards
- Setting due dates and reminders
- Adding labels and tags
- Moving cards between lists
- Archiving and deleting cards

**Collaboration Features:**
- Understanding member roles and permissions
- Using comments and mentions (@username)
- Activity feed and notifications
- Watching boards and cards
- Sharing boards and cards

**Workflow Management:**
- Understanding card movement patterns
- Following established workflows
- When to create new cards vs update existing
- How to track progress and status
- Using filters and views effectively

**Advanced Features:**
- Power-Ups and integrations (if used)
- Automation rules and Butler commands
- Custom fields and card properties
- Board templates and card templates
- Reporting and analytics (if available)
- Calendar view and timeline view

**Best Practices:**
- Card naming conventions
- Description and detail standards
- When to use labels vs lists
- How to maintain board organization
- Update frequency expectations
- Communication via comments
- When to archive vs delete

**Mobile Access:**
- Brief note on mobile app usage
- Mobile-specific features and limitations
- Notifications and updates on mobile

**Keyboard Shortcuts:**
- Common shortcuts for efficiency (if commonly used)
- Quick actions and commands

### Step 7: Deliver Output
Create the final deliverable:
- **Primary format**: Google Sheet or Google Doc (cloud-based, accessible to user)
- **Backup format**: Save markdown version in `.tmp/trello_onboarding_guide.md`
- Include all sections from Step 6
- Format should be clear, scannable, and actionable
- Include visual descriptions or examples where helpful
- Provide links to key boards (if shareable)

## Outputs

### Primary Deliverable
- **Google Sheet/Doc**: "Trello Onboarding Guide - [Employee Name/Date]"
  - Contains all sections: Overview, Key Boards, Lists/Cards Summary, Navigation Tips
  - Formatted for easy reading and reference
  - Shareable link provided to user
  - Links to key boards (where appropriate and shareable)

### Intermediate Files (in `.tmp/`)
- `trello/board_list.json` - List of all discovered boards with metadata
- `trello/boards/{board_name}/metadata.json` - Board metadata and settings
- `trello/boards/{board_name}/lists.json` - List structure and analysis
- `trello/boards/{board_name}/cards.json` - Card patterns and analysis
- `trello/boards/{board_name}/workflow.json` - Workflow patterns identified
- `trello/use_case_analysis.json` - Categorization by use case
- `trello_onboarding_guide.md` - Markdown version of the guide

## Edge Cases

### API and Authentication
- **MCP server unavailable**: Fall back to direct Trello API client
- **Token expiration**: Log error, prompt user to refresh token
- **Insufficient permissions**: Identify which boards are inaccessible, note in output
- **Rate limiting**: Trello API has rate limits, implement exponential backoff
- **Large boards**: Sample cards if board has >1000 cards, focus on structure and patterns

### Data Quality
- **Empty or minimal boards**: Note in output, still include if potentially important
- **Very large boards**: Focus on structure and key lists, sample card patterns
- **Archived lists/cards**: Note presence but focus on active items
- **Private boards**: Only analyze if accessible, respect privacy settings

### Analysis Challenges
- **Ambiguous board purpose**: Use name, list names, and card patterns to infer
- **Multiple purposes per board**: List all identified purposes, prioritize most common
- **Personal vs team boards**: Focus on team/organization boards, filter personal if possible
- **Deprecated boards**: Identify and exclude from onboarding guide (or note as legacy)

### Privacy and Security
- **Sensitive card content**: Don't include actual card descriptions in final deliverable, only patterns
- **Access limitations**: Only analyze boards the API token is authorized for
- **Confidential information**: Anonymize any examples used
- **Board permissions**: Respect board visibility and sharing settings

### Output Formatting
- **Many boards**: Organize by category, use clear headings and hierarchy
- **Complex workflows**: Use clear formatting, consider flowcharts or structured descriptions
- **Long document**: Break into logical sections, use table of contents
- **Missing data**: Clearly indicate when information is unavailable or requires additional permissions

## Success Criteria
- Onboarding guide is comprehensive yet concise (readable in 15-20 minutes)
- All key boards (pipeline, project, task) are identified and documented
- Board structures (lists, cards, labels) are accurately described
- Navigation tips are practical and actionable
- Output is accessible (cloud-based deliverable)
- Guide helps new employee understand which boards to use and how to use them effectively

## Notes

### Trello API Constraints
- **Rate limits**: Trello API has rate limits (typically 300 requests per 10 seconds per API key)
- **Authentication**: Requires API key and token (OAuth or app token)
- **Pagination**: Use pagination for large result sets (cards, actions)
- **Webhooks**: May be used for real-time updates, but not required for analysis
- **Power-Ups**: Some Power-Ups may have separate APIs or limitations

### Analysis Approach
- Focus on structure and patterns, not individual card content
- Look for patterns: list names, card movement, labels, member assignments
- Use board and list names as indicators of purpose
- Consider card activity and movement as indicators of workflow
- Sample cards to understand patterns without reading every card

### Privacy and Security
- Only access boards the API token is authorized for
- Don't store or share actual card content in final deliverable
- Aggregate and anonymize data in summaries
- Respect board visibility and sharing settings
- Focus on structure and metadata more than actual card content

### MCP Integration
- If MCP Trello server is available, prefer MCP methods over direct API calls
- Document which data sources were used (MCP vs direct API)
- Handle MCP server errors gracefully with fallback to direct API

## Self-Annealing Notes
- If API rate limits are consistently hit, consider implementing more aggressive sampling or caching
- If analysis misses important boards, update search and filtering logic
- If output format doesn't work well, adjust template based on user feedback
- Document any company-specific Trello patterns discovered for future onboarding tasks
- If boards are organized in teams or organizations, consider analyzing team structure
- Track which boards are most useful to new employees for future prioritization
- If automation (Butler, Power-Ups) is heavily used, document common automation patterns
- If card templates are common, document standard card structures
- If workflows are complex, consider creating visual workflow diagrams
