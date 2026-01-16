# Onboard New Employee to Gmail Workspace

## Goal
Create a comprehensive Gmail onboarding guide for a new employee by analyzing email usage patterns, templates, labels, and communication workflows. The output should help the new employee understand how the company uses Gmail, key use cases and templates, and guidelines for effective email communication.

## Inputs
- Gmail workspace/domain identifier
- Gmail API credentials (from `.env` as `GMAIL_API_KEY` or via MCP server, or OAuth token)
- New employee's name and role (optional, for personalization)
- Focus areas: email usage patterns, templates, labels, and communication guidelines

## Tools/Scripts to Use
- MCP Gmail server (if available) - For API interactions via MCP protocol
- `execution/gmail_api_client.py` - For direct Gmail API interactions
- Google OAuth credentials (`credentials.json`, `token.json`) - For Gmail API authentication
- Google Sheets API (if available) - For creating the onboarding document as a deliverable

## Process

### Step 1: Authenticate and Access Gmail
1. Authenticate with Gmail API using OAuth credentials or API key from `.env`
2. Verify access to Gmail workspace/domain
3. Check available scopes and permissions
4. Store authentication status in `.tmp/gmail/auth_status.json`

### Step 2: Analyze Email Usage Patterns
1. Analyze sent emails (sample from last 30-90 days, or configurable timeframe):
   - Categorize by recipient domain:
     - External emails (non-company domain)
     - Internal emails (company domain)
   - Identify email types:
     - Sales outreach/follow-ups
     - Customer support
     - Internal communications
     - Meeting requests/invitations
     - Reports/updates
   - Analyze subject line patterns
   - Identify common email threads and conversation patterns
2. Store analysis in `.tmp/gmail/usage_patterns.json`

### Step 3: Gather Templates and Signatures
1. List Gmail templates (if using Gmail templates feature):
   - Template names and purposes
   - Template content (subject and body)
   - Usage frequency or context
2. Check for company email signatures:
   - Standard signature format
   - Required elements (name, title, contact info, disclaimers)
   - Variations by role/department
3. Identify common email patterns:
   - Greeting styles
   - Closing styles
   - Professional tone indicators
4. Store template data in `.tmp/gmail/templates.json`

### Step 4: Analyze Labels and Organization
1. List all labels in the workspace (if accessible):
   - Label names and hierarchy
   - Label purposes (infer from names and usage)
   - Common label patterns
2. Identify organizational systems:
   - Project-based labels
   - Client/customer labels
   - Priority/status labels
   - Department/team labels
3. Analyze filtering rules (if accessible):
   - Common auto-labeling patterns
   - Important filters to understand
4. Store label data in `.tmp/gmail/labels.json`

### Step 5: Identify Communication Guidelines
1. Analyze email patterns to infer guidelines:
   - Response time expectations (based on email frequency and urgency indicators)
   - CC/BCC usage patterns
   - Thread management practices
   - Attachment handling
2. Identify sales-specific practices (if applicable):
   - Follow-up cadences
   - Outreach templates
   - CRM integration patterns
3. Note any compliance or legal requirements:
   - Email disclaimers
   - Confidentiality notices
   - Required signatures
4. Store guidelines in `.tmp/gmail/guidelines.json`

### Step 6: Summarize Gmail's Role
Based on analysis, determine:
1. Primary use cases:
   - External outreach (sales, partnerships, customer communication)
   - Internal communications (team updates, coordination)
   - Sales follow-ups and pipeline management
   - Customer support
   - Documentation and record-keeping
2. Gmail's role in company workflows:
   - How it integrates with other tools
   - When Gmail is preferred vs other communication channels
   - Key business functions supported
3. Communication culture:
   - Formality level
   - Response expectations
   - Preferred communication styles

### Step 7: Create Onboarding Document
Generate a comprehensive onboarding document that includes:

#### A. Gmail's Role in the Company
- Overview of how the company uses Gmail
- Primary use cases identified (external outreach, internal comms, sales follow-ups, etc.)
- Gmail's place in the communication ecosystem
- When to use Gmail vs other tools (Slack, meetings, etc.)

#### B. Key Use Cases
Document the main ways Gmail is used:

**External Outreach:**
- Sales prospecting and follow-ups
- Customer communication
- Partnership inquiries
- Vendor communications
- Any specific templates or approaches used

**Internal Communications:**
- Team updates and coordination
- Cross-department collaboration
- Meeting coordination
- Status updates and reports

**Sales Follow-ups:**
- Pipeline management via email
- Customer relationship maintenance
- Quote and proposal follow-ups
- Contract and negotiation communications

**Other Use Cases:**
- Any additional identified use cases
- Specialized workflows or processes

For each use case, include:
- When it's used
- Common patterns or templates
- Best practices observed

#### C. Templates and Resources
- **Available Templates**: List of Gmail templates with descriptions
  - Template name
  - Purpose and when to use
  - Key elements or customization points
- **Email Signatures**: Standard signature format and requirements
- **Common Email Patterns**: Examples of effective email structures
- **Quick Reference**: Common phrases, greetings, closings used

#### D. Guidelines for Using Gmail
Practical guidelines covering:

**Email Composition:**
- Subject line best practices (based on observed patterns)
- Greeting and closing conventions
- Tone and professionalism expectations
- When to use formal vs casual language

**Organization:**
- Label system overview and how to use it
- Important labels to know
- Filtering and organization best practices
- Inbox management tips

**Communication Practices:**
- Response time expectations
- When to reply vs reply all
- CC/BCC usage guidelines
- Thread management (when to start new thread vs reply)
- Attachment handling

**Sales-Specific Guidelines (if applicable):**
- Follow-up cadences and timing
- Outreach best practices
- Template usage for sales emails
- CRM integration and tracking

**Compliance and Legal:**
- Required disclaimers or signatures
- Confidentiality requirements
- Data handling guidelines
- Email retention policies (if applicable)

**Technical Tips:**
- Search functionality and tips
- Keyboard shortcuts (if commonly used)
- Mobile access considerations
- Integration with other tools (calendar, drive, etc.)

### Step 8: Deliver Output
Create the final deliverable:
- **Primary format**: Google Sheet or Google Doc (cloud-based, accessible to user)
- **Backup format**: Save markdown version in `.tmp/gmail_onboarding_guide.md`
- Include all sections from Step 7
- Format should be clear, scannable, and actionable
- Include examples where helpful (anonymized or templated)

## Outputs

### Primary Deliverable
- **Google Sheet/Doc**: "Gmail Onboarding Guide - [Employee Name/Date]"
  - Contains all sections: Gmail's Role, Use Cases, Templates, Guidelines
  - Formatted for easy reading and reference
  - Shareable link provided to user

### Intermediate Files (in `.tmp/`)
- `gmail/auth_status.json` - Authentication and access information
- `gmail/usage_patterns.json` - Analysis of email usage patterns
- `gmail/templates.json` - Gmail templates and common patterns
- `gmail/labels.json` - Label structure and organization
- `gmail/guidelines.json` - Inferred communication guidelines
- `gmail_onboarding_guide.md` - Markdown version of the guide

## Edge Cases

### API and Authentication
- **MCP server unavailable**: Fall back to direct Gmail API client
- **OAuth token expiration**: Log error, prompt user to refresh token
- **Insufficient permissions**: Identify which data is inaccessible, note in output
- **Rate limiting**: Gmail API has daily quotas, implement exponential backoff
- **Large email volumes**: Sample emails (e.g., every Nth email) if account has >10,000 emails in timeframe

### Data Quality
- **No templates found**: Note that templates may be managed outside Gmail or not used
- **Limited label access**: Work with available labels, note limitations
- **Private emails**: Only analyze emails the API has access to, respect privacy
- **Deleted emails**: Handle gracefully, don't break on missing email data

### Analysis Challenges
- **Ambiguous usage patterns**: Use subject lines, recipients, and content patterns to infer
- **Multiple use cases per email**: Categorize by primary purpose
- **No clear patterns**: Document general observations, note variability
- **Personal vs business emails**: Focus on business-related patterns, filter personal if possible

### Privacy and Security
- **Email content**: Don't include actual email content in final deliverable, only patterns and examples
- **Sensitive information**: Anonymize any examples used
- **Access limitations**: Only analyze data the API token is authorized for
- **Compliance**: Ensure analysis respects email privacy and company policies

### Output Formatting
- **Many templates**: Organize by category or use case
- **Complex guidelines**: Use clear sections, bullet points, and examples
- **Long document**: Break into logical sections, use table of contents
- **Missing data**: Clearly indicate when information is unavailable or requires additional permissions

## Success Criteria
- Onboarding guide is comprehensive yet concise (readable in 15-20 minutes)
- Gmail's role in the company is clearly explained
- Key use cases are identified and documented with examples
- Templates and resources are accessible and actionable
- Guidelines are practical and based on actual usage patterns
- Output is accessible (cloud-based deliverable)
- Guide helps new employee understand email communication expectations

## Notes

### Gmail API Constraints
- **Quotas**: Gmail API has daily quotas (varies by project type)
- **Scopes required**: `gmail.readonly` for reading emails, `gmail.labels` for labels, `gmail.settings.basic` for templates
- **Pagination**: Use page tokens for large result sets
- **Message format**: Messages are in RFC 2822 format, may need parsing
- **History limitations**: API may have limitations on historical data access

### Analysis Approach
- Focus on patterns and structure, not individual email content
- Look for recurring themes: subject line patterns, recipient types, email types
- Use metadata (labels, timestamps, recipients) to infer usage patterns
- Consider email frequency and timing to understand communication culture
- Sample emails rather than analyzing every single one for large accounts

### Privacy and Security
- Only access emails the API token is authorized for
- Don't store or share actual email content in final deliverable
- Aggregate and anonymize data in summaries
- Respect email privacy and company policies
- Consider using email metadata (subject, labels, timestamps) more than content

### MCP Integration
- If MCP Gmail server is available, prefer MCP methods over direct API calls
- Document which data sources were used (MCP vs direct API)
- Handle MCP server errors gracefully with fallback to direct API

## Self-Annealing Notes
- If API quotas are consistently hit, consider implementing more aggressive sampling or caching
- If analysis misses important patterns, update categorization logic
- If output format doesn't work well, adjust template based on user feedback
- Document any company-specific email practices discovered for future onboarding tasks
- If templates are managed outside Gmail, note this and suggest checking other locations
- Track which guidelines are most useful to new employees for future prioritization
- If email volume is too high, refine sampling strategy or focus on most recent/relevant emails
