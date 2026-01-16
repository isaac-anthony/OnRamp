# Onboard New Employee to SmartSuite Workspace

## Goal
Create a comprehensive SmartSuite onboarding guide for a new employee by analyzing the workspace structure, solutions, tables, views, and sales-related fields. The output should help the new employee understand how the company uses SmartSuite, which solutions and views are most relevant, key fields to understand, and how to effectively navigate the platform.

## Inputs
- SmartSuite workspace identifier or name
- SmartSuite API credentials (from `.env` as `SMARTSUITE_API_KEY` or via MCP server)
- New employee's name and role (optional, for personalization)
- Focus areas: workspace structure, solutions, tables, views, and sales-related fields

## Tools/Scripts to Use
- MCP SmartSuite server (if available) - For API interactions via MCP protocol
- `execution/smartsuite_api_client.py` - For direct SmartSuite API interactions
- Google Sheets API (if available) - For creating the onboarding document as a deliverable

## Process

### Step 1: Authenticate and Discover Workspace Structure
1. Authenticate with SmartSuite API using credentials from `.env` or via MCP server
2. Fetch workspace information:
   - Workspace name, ID, and metadata
   - Workspace settings and configuration
3. Store workspace metadata in `.tmp/smartsuite/workspace_info.json`

### Step 2: Gather Solutions Data
1. List all solutions in the workspace
2. For each solution, fetch:
   - Solution name, ID, and description
   - Solution type and category
   - Associated tables and their relationships
   - Access permissions and sharing settings
3. Identify sales-related solutions (keywords: "sales", "revenue", "deals", "accounts", "clients", "customers", "pipeline", "leads", "prospects", "opportunities", "quotes", "invoices")
4. Store solution data in `.tmp/smartsuite/solutions.json`

### Step 3: Gather Tables and Views Data
For each solution (prioritizing sales-related):
1. List all tables within the solution
2. For each table, fetch:
   - Table name, ID, and description
   - Table structure and schema
   - Field definitions (name, type, options, validation rules)
   - Relationships to other tables
   - Record count and activity metrics
3. List all views for each table
4. For each view, fetch:
   - View name, ID, and type (list, board, calendar, etc.)
   - View filters and sorting criteria
   - View columns/fields displayed
   - View permissions and sharing
5. Identify sales-related fields across all tables:
   - Fields with sales keywords in name or description
   - Fields used in sales-related views
   - Custom fields specific to sales processes
6. Store table and view data in `.tmp/smartsuite/tables/{solution_name}/` and `.tmp/smartsuite/views/{table_name}/`

### Step 4: Analyze Usage Patterns
1. Analyze workspace structure to identify:
   - Primary use cases and workflows
   - Most active solutions and tables (if activity data available)
   - Common field types and their purposes
   - Relationship patterns between tables
2. Summarize what the company uses SmartSuite for:
   - Primary business functions (e.g., CRM, project management, operations)
   - Key workflows and processes
   - Data organization patterns
   - Integration points (if visible)
3. Identify critical solutions and views for new employee:
   - Based on role (if provided) or most commonly used
   - Sales-related solutions and views (if role involves sales)
   - Solutions with most tables/views (indicating importance)
4. Store analysis in `.tmp/smartsuite/usage_analysis.json`

### Step 5: Create Onboarding Document
Generate a comprehensive onboarding document that includes:

#### A. Overview of SmartSuite
- Brief introduction to SmartSuite as a platform
- How this company uses SmartSuite (primary use cases identified)
- Workspace structure and organization approach
- Key business functions supported by SmartSuite

#### B. Key Solutions and Views
For each relevant solution:
- **Solution name and purpose**: What this solution is used for
- **Key tables**: Important tables within the solution
- **Essential views**: Views the onboardee should know about
  - View name and type (list, board, calendar, etc.)
  - What this view shows and when to use it
  - Key filters or sorting applied
- **Access level**: How to access this solution

Organize by priority:
- **Must-know solutions**: Critical for daily work
- **Sales solutions**: Sales-specific solutions and their purposes
- **Supporting solutions**: Other important solutions
- **Reference solutions**: Nice-to-know based on role

#### C. Relevant Fields Guide
For key tables, document important fields:
- **Field name and type**: What the field is called and its data type
- **Purpose**: What information this field stores
- **Usage**: When and how this field is used
- **Validation/Options**: Important constraints or dropdown values
- **Relationships**: If field links to other tables

Focus on:
- Sales-related fields (if applicable)
- Custom fields with business logic
- Fields used in key views
- Fields that require specific input formats or values

#### D. How to Navigate SmartSuite Guide
Practical navigation guide covering:
- **Workspace navigation**: How to access solutions, tables, and views
- **View types**: Understanding list, board, calendar, and other view types
- **Filtering and sorting**: How to find and organize records
- **Creating and editing records**: How to add/update data
- **Field types**: Understanding different field types (text, number, date, dropdown, relationship, etc.)
- **Relationships**: How tables connect and how to use relationship fields
- **Search functionality**: How to search across the workspace
- **Views customization**: How to create personal views (if permissions allow)
- **Notifications and updates**: How to stay informed of changes
- **Mobile access**: Brief note on mobile app usage (if relevant)

### Step 6: Deliver Output
Create the final deliverable:
- **Primary format**: Google Sheet or Google Doc (cloud-based, accessible to user)
- **Backup format**: Save markdown version in `.tmp/smartsuite_onboarding_guide.md`
- Include all sections from Step 5
- Format should be clear, scannable, and actionable
- Include visual descriptions of navigation paths where helpful

## Outputs

### Primary Deliverable
- **Google Sheet/Doc**: "SmartSuite Onboarding Guide - [Employee Name/Date]"
  - Contains all sections: Overview, Solutions/Views, Fields Guide, Navigation Guide
  - Formatted for easy reading and reference
  - Shareable link provided to user

### Intermediate Files (in `.tmp/`)
- `smartsuite/workspace_info.json` - Workspace metadata and structure
- `smartsuite/solutions.json` - All solutions with metadata
- `smartsuite/tables/{solution_name}/` - Table schemas and field definitions per solution
- `smartsuite/views/{table_name}/` - View configurations per table
- `smartsuite/usage_analysis.json` - Analysis of usage patterns and key components
- `smartsuite_onboarding_guide.md` - Markdown version of the guide

## Edge Cases

### API and Authentication
- **MCP server unavailable**: Fall back to direct API client
- **Token expiration**: Log error, prompt user to refresh credentials
- **Insufficient permissions**: Identify which solutions/tables are inaccessible, note in output
- **Rate limiting**: Implement exponential backoff (1s, 2s, 4s, 8s delays)
- **Large workspaces**: Prioritize sales-related and most active solutions if workspace is very large

### Data Quality
- **Empty solutions/tables**: Note in output, still include in guide with "newly created" or "low usage" note
- **Complex relationships**: Document clearly, use diagrams or structured text to explain
- **Missing descriptions**: Infer purpose from table/view names and field patterns
- **Deprecated solutions**: Identify and exclude from onboarding guide (or note as legacy)

### Analysis Challenges
- **Ambiguous solution purpose**: Use solution name, table names, and field patterns to infer
- **Multiple use cases per solution**: List all identified purposes, prioritize most common
- **No clear sales focus**: Still document all solutions, but note general workspace structure
- **Custom field complexity**: Focus on most commonly used or most important custom fields

### Output Formatting
- **Many solutions**: Organize by category, use clear headings and hierarchy
- **Complex field relationships**: Use clear formatting, consider tables or structured lists
- **Long navigation paths**: Break into logical steps, use numbered lists
- **Missing data**: Clearly indicate when information is unavailable or requires additional permissions

## Success Criteria
- Onboarding guide is comprehensive yet concise (readable in 15-20 minutes)
- All sales-related solutions, tables, and views are identified and documented
- Key fields are accurately described with their business purpose
- Navigation guide is actionable - new employee knows how to access and use SmartSuite
- Output is accessible (cloud-based deliverable)
- Guide reflects actual workspace structure and usage patterns

## Notes

### SmartSuite API Constraints
- API rate limits: Check SmartSuite API documentation for current limits
- Pagination: Use cursor-based or offset pagination for large datasets
- Required permissions: Ensure API token has read access to solutions, tables, and views
- Field types: Document all field types encountered (text, number, date, dropdown, relationship, formula, etc.)

### Analysis Approach
- Focus on structure and purpose, not individual record data
- Look for patterns: common field names, view types, solution organization
- Consider solution and table names as indicators of business function
- Use field relationships to understand data flow and processes
- Prioritize solutions with more tables/views as likely more important

### Privacy and Security
- Only access data the API token is authorized for
- Don't include sensitive record data in final deliverable
- Focus on structure and schema, not actual business data
- Respect workspace permissions and sharing settings

### MCP Integration
- If MCP SmartSuite server is available, prefer MCP methods over direct API calls
- Document which data sources were used (MCP vs direct API)
- Handle MCP server errors gracefully with fallback to direct API

## Self-Annealing Notes
- If API rate limits are consistently hit, consider implementing batch processing or caching
- If analysis misses important solutions, update filtering logic to include additional keywords or patterns
- If output format doesn't work well, adjust template based on user feedback
- Document any workspace-specific patterns discovered for future onboarding tasks
- If field relationships are complex, consider creating visual diagrams or more structured documentation
- Track which solutions/views are most useful to new employees for future prioritization
