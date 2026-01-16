# Onboard New Employee to Google Sheets Workspace

## Goal
Create a comprehensive Google Sheets onboarding guide for a new employee by analyzing spreadsheet usage patterns, key sheets, data structures, and workflows. The output should help the new employee understand how the company uses Google Sheets, which sheets are most important, their structure, and how to navigate and use them effectively.

## Inputs
- Google Workspace identifier or domain
- Google Sheets API credentials (from `.env` as `GOOGLE_SHEETS_API_KEY` or via MCP server, or OAuth token)
- New employee's name and role (optional, for personalization)
- Focus areas: sales data, client info, project timelines, and other key use cases

## Tools/Scripts to Use
- MCP Google Sheets server (if available) - For API interactions via MCP protocol
- `execution/google_sheets_api_client.py` - For direct Google Sheets API interactions
- Google OAuth credentials (`credentials.json`, `token.json`) - For Google Sheets API authentication
- Google Drive API (if available) - For discovering and accessing spreadsheets
- Google Sheets API (if available) - For creating the onboarding document as a deliverable

## Process

### Step 1: Authenticate and Discover Spreadsheets
1. Authenticate with Google Sheets API using OAuth credentials or API key from `.env`
2. Search for spreadsheets in Google Drive:
   - List all spreadsheets accessible to the workspace
   - Filter by ownership (company-owned vs personal)
   - Identify shared spreadsheets and their sharing settings
3. Categorize spreadsheets by potential use case (based on names and metadata):
   - Sales data sheets
   - Client/customer information sheets
   - Project timelines and tracking sheets
   - Financial/budget sheets
   - Reporting/analytics sheets
   - Other business function sheets
4. Store spreadsheet metadata in `.tmp/google_sheets/spreadsheet_list.json`

### Step 2: Analyze Key Spreadsheets
For each identified spreadsheet (prioritizing sales, client, and project-related):

1. **Fetch Spreadsheet Metadata:**
   - Spreadsheet name, ID, and description
   - Owner and sharing permissions
   - Last modified date and modification frequency
   - Number of sheets within the spreadsheet
   - Collaborators and access levels

2. **Analyze Spreadsheet Structure:**
   - List all sheets (tabs) within the spreadsheet
   - For each sheet, identify:
     - Sheet name and purpose (infer from structure)
     - Number of rows and columns used
     - Data organization patterns (headers, sections, tables)
     - Key columns/fields
     - Data types and formats used
     - Formulas and calculations present
     - Conditional formatting rules
     - Data validation rules
     - Charts, graphs, or visualizations

3. **Identify Data Patterns:**
   - Sales data patterns (deals, pipeline, revenue, metrics)
   - Client information structure (contact details, history, notes)
   - Project timeline formats (Gantt-style, task lists, milestones)
   - Reporting structures (summaries, dashboards, KPIs)
   - Data relationships and dependencies

4. **Document Key Features:**
   - Important formulas or calculations
   - Pivot tables or data analysis features
   - Import/export patterns
   - Integration with other tools (if visible)
   - Automation or scripts (if accessible)

5. Store detailed analysis in `.tmp/google_sheets/spreadsheets/{spreadsheet_name}/`

### Step 3: Categorize by Use Case
Based on analysis, categorize spreadsheets:

1. **Sales Data Sheets:**
   - Pipeline tracking
   - Revenue reporting
   - Deal tracking
   - Sales metrics and KPIs
   - Territory or account management

2. **Client Information Sheets:**
   - Customer databases
   - Contact lists
   - Account information
   - Client history or notes
   - Relationship tracking

3. **Project Timelines:**
   - Gantt charts or timeline views
   - Task tracking
   - Milestone tracking
   - Resource allocation
   - Project status dashboards

4. **Other Key Use Cases:**
   - Financial tracking
   - Inventory management
   - Reporting and analytics
   - Data collection forms
   - Team coordination

### Step 4: Identify Most Important Sheets
Prioritize sheets for onboarding based on:
- Frequency of updates (most recently modified)
- Number of collaborators (indicates importance)
- Complexity and data volume
- Role relevance (if employee role provided)
- Integration with other tools or processes

### Step 5: Summarize Sheets' Role
Based on analysis, determine:
1. Primary use cases:
   - Sales data management and tracking
   - Client information storage and management
   - Project timeline and task management
   - Reporting and analytics
   - Data collection and collaboration
2. Google Sheets' role in company workflows:
   - How it integrates with other tools
   - When Sheets is preferred vs other tools
   - Key business functions supported
3. Data management culture:
   - How data is organized
   - Collaboration patterns
   - Update and maintenance practices

### Step 6: Create Onboarding Document
Generate a comprehensive onboarding document that includes:

#### A. Overview of Google Sheets' Role
- How the company uses Google Sheets
- Primary use cases identified (sales data, client info, project timelines, etc.)
- Google Sheets' place in the data management ecosystem
- When to use Sheets vs other tools (databases, project management tools, etc.)
- Collaboration and sharing culture

#### B. Key Sheets the Onboardee Will Use
For each important spreadsheet, provide:

**Spreadsheet Name and Purpose:**
- What this spreadsheet is used for
- Who uses it and when
- How often it's updated

**Structure Overview:**
- Number of sheets (tabs) and their purposes
- Key columns/fields and what they mean
- Data organization approach
- Important sections or areas

**Key Features:**
- Important formulas or calculations to understand
- Data validation rules or constraints
- Conditional formatting that provides visual cues
- Charts or visualizations and what they show
- Any automation or scripts

**How to Use It:**
- When to access this spreadsheet
- What information to look for
- How to add or update data (if applicable)
- What not to modify (if read-only or restricted)
- Common workflows or processes

Organize by priority:
- **Must-know sheets**: Critical for daily work
- **Sales sheets**: Sales data and tracking spreadsheets
- **Client sheets**: Client information and management
- **Project sheets**: Project timelines and task tracking
- **Reference sheets**: Important but less frequently used
- **Supporting sheets**: Nice-to-know based on role

#### C. Example Sheet Structures
Provide examples of common structures:

**Sales Data Sheet Example:**
- Typical columns (Deal Name, Stage, Value, Close Date, Owner, etc.)
- How pipeline stages are tracked
- Revenue calculations and formulas
- Common views or filters used

**Client Information Sheet Example:**
- Typical columns (Company, Contact, Email, Status, Notes, etc.)
- How client data is organized
- Relationship tracking approach
- Update and maintenance practices

**Project Timeline Sheet Example:**
- Timeline structure (dates, tasks, dependencies)
- How milestones are tracked
- Resource allocation format
- Status tracking approach

**Reporting Sheet Example:**
- Dashboard structure
- Summary sections
- Data source references
- Update frequency and process

#### D. Tips on Navigating Sheets Effectively
Practical navigation and usage guide:

**Basic Navigation:**
- How to find and access spreadsheets
- Understanding the Sheets interface
- Navigating between sheets (tabs) within a spreadsheet
- Using search and find functionality

**Viewing and Understanding Data:**
- How to read and interpret spreadsheet structure
- Understanding formulas (viewing formula bar, understanding references)
- Reading conditional formatting and color coding
- Understanding charts and visualizations
- Using filters and sorting

**Working with Data:**
- How to add new rows or columns (if permitted)
- How to update existing data
- Understanding data validation and constraints
- Using dropdown lists and other input controls
- Copying and pasting data effectively

**Collaboration Features:**
- Understanding sharing and permissions
- Using comments and suggestions
- Real-time collaboration best practices
- Version history and change tracking
- Notifications and updates

**Advanced Features:**
- Using pivot tables (if applicable)
- Understanding imported data and data connections
- Using Google Sheets functions and formulas
- Creating charts and visualizations
- Using add-ons or extensions (if common)

**Best Practices:**
- When to create new sheets vs use existing
- Data entry standards and conventions
- How to maintain data integrity
- Backup and version control awareness
- When to ask for help or clarification

**Mobile Access:**
- Brief note on mobile app usage (if relevant)
- Limitations and considerations

### Step 7: Deliver Output
Create the final deliverable:
- **Primary format**: Google Sheet or Google Doc (cloud-based, accessible to user)
- **Backup format**: Save markdown version in `.tmp/google_sheets_onboarding_guide.md`
- Include all sections from Step 6
- Format should be clear, scannable, and actionable
- Include visual descriptions or examples where helpful
- Provide links to key spreadsheets (if shareable)

## Outputs

### Primary Deliverable
- **Google Sheet/Doc**: "Google Sheets Onboarding Guide - [Employee Name/Date]"
  - Contains all sections: Overview, Key Sheets, Example Structures, Navigation Tips
  - Formatted for easy reading and reference
  - Shareable link provided to user
  - Links to key spreadsheets (where appropriate and shareable)

### Intermediate Files (in `.tmp/`)
- `google_sheets/spreadsheet_list.json` - List of all discovered spreadsheets with metadata
- `google_sheets/spreadsheets/{spreadsheet_name}/metadata.json` - Spreadsheet metadata
- `google_sheets/spreadsheets/{spreadsheet_name}/structure.json` - Sheet structure and analysis
- `google_sheets/spreadsheets/{spreadsheet_name}/sample_data.json` - Sample data patterns (anonymized)
- `google_sheets/use_case_analysis.json` - Categorization by use case
- `google_sheets_onboarding_guide.md` - Markdown version of the guide

## Edge Cases

### API and Authentication
- **MCP server unavailable**: Fall back to direct Google Sheets API client
- **OAuth token expiration**: Log error, prompt user to refresh token
- **Insufficient permissions**: Identify which spreadsheets are inaccessible, note in output
- **Rate limiting**: Google Sheets API has quotas, implement exponential backoff
- **Large spreadsheets**: Sample data or focus on structure if spreadsheet is very large (>100K cells)

### Data Quality
- **Empty or minimal spreadsheets**: Note in output, still include if potentially important
- **Very large spreadsheets**: Focus on structure and key areas, sample data patterns
- **Complex formulas**: Document purpose and inputs/outputs, don't need to fully reverse-engineer
- **External data connections**: Note presence, may not be able to access external sources

### Analysis Challenges
- **Ambiguous spreadsheet purpose**: Use name, structure, and data patterns to infer
- **Multiple purposes per spreadsheet**: List all identified purposes, prioritize most common
- **Personal vs business spreadsheets**: Focus on business-related, filter personal if possible
- **Deprecated spreadsheets**: Identify and exclude from onboarding guide (or note as legacy)

### Privacy and Security
- **Sensitive data**: Don't include actual data values in final deliverable, only structure and patterns
- **Access limitations**: Only analyze spreadsheets the API token is authorized for
- **Confidential information**: Anonymize any examples used
- **Sharing permissions**: Respect spreadsheet sharing settings

### Output Formatting
- **Many spreadsheets**: Organize by category, use clear headings and hierarchy
- **Complex structures**: Use clear formatting, consider tables or structured lists
- **Long document**: Break into logical sections, use table of contents
- **Missing data**: Clearly indicate when information is unavailable or requires additional permissions

## Success Criteria
- Onboarding guide is comprehensive yet concise (readable in 15-20 minutes)
- All key spreadsheets (sales, client, project) are identified and documented
- Sheet structures are accurately described with key fields and purposes
- Navigation tips are practical and actionable
- Output is accessible (cloud-based deliverable)
- Guide helps new employee understand which sheets to use and how to use them effectively

## Notes

### Google Sheets API Constraints
- **Quotas**: Google Sheets API has daily quotas (varies by project type)
- **Scopes required**: `https://www.googleapis.com/auth/spreadsheets.readonly` for reading
- **Batch requests**: Use batch requests for efficiency when reading multiple ranges
- **Large ranges**: May need to read in chunks for very large data ranges
- **Formula evaluation**: May need to read calculated values separately from formulas

### Analysis Approach
- Focus on structure and organization, not individual data values
- Look for patterns: column names, data types, formulas, formatting
- Use spreadsheet and sheet names as indicators of purpose
- Consider data volume and update frequency as indicators of importance
- Sample data to understand patterns without reading entire large spreadsheets

### Privacy and Security
- Only access spreadsheets the API token is authorized for
- Don't store or share actual data values in final deliverable
- Aggregate and anonymize data in summaries
- Respect spreadsheet sharing settings and permissions
- Focus on structure and metadata more than actual data content

### MCP Integration
- If MCP Google Sheets server is available, prefer MCP methods over direct API calls
- Document which data sources were used (MCP vs direct API)
- Handle MCP server errors gracefully with fallback to direct API

## Self-Annealing Notes
- If API quotas are consistently hit, consider implementing more aggressive sampling or caching
- If analysis misses important spreadsheets, update search and filtering logic
- If output format doesn't work well, adjust template based on user feedback
- Document any company-specific spreadsheet patterns discovered for future onboarding tasks
- If spreadsheets are organized in Drive folders, consider analyzing folder structure
- Track which sheets are most useful to new employees for future prioritization
- If formulas are complex, consider creating a separate reference document
- If data connections or imports are common, document the integration patterns
