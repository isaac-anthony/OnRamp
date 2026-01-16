# Onboard New Employee to Google Calendar Workspace

## Goal
Create a comprehensive Google Calendar onboarding guide for a new employee by analyzing calendar usage patterns, scheduling practices, meeting types, and appointment booking workflows. The output should help the new employee understand how the company uses Google Calendar, especially for scheduling appointments (Calendly-like functionality), scheduling norms, and how to use Calendar effectively for both internal meetings and client calls.

## Inputs
- Google Workspace identifier or domain
- Google Calendar API credentials (from `.env` as `GOOGLE_CALENDAR_API_KEY` or via MCP server, or OAuth token)
- New employee's name and role (optional, for personalization)
- Focus areas: appointment scheduling, internal meetings, client calls, and scheduling norms

## Tools/Scripts to Use
- MCP Google Calendar server (if available) - For API interactions via MCP protocol
- `execution/google_calendar_api_client.py` - For direct Google Calendar API interactions
- Google OAuth credentials (`credentials.json`, `token.json`) - For Google Calendar API authentication
- Google Sheets API (if available) - For creating the onboarding document as a deliverable

## Process

### Step 1: Authenticate and Access Calendar
1. Authenticate with Google Calendar API using OAuth credentials or API key from `.env`
2. Verify access to primary calendar and shared calendars
3. Check available calendars in the workspace:
   - Primary calendar
   - Shared calendars (team, department, resource calendars)
   - Calendar subscriptions
4. Store calendar metadata in `.tmp/google_calendar/calendar_list.json`

### Step 2: Analyze Calendar Usage Patterns
1. Analyze calendar events from recent period (last 30-90 days, or configurable timeframe):
   - Categorize events by type:
     - Internal meetings (company domain attendees)
     - Client calls (external attendees)
     - Appointment bookings (scheduled via booking links)
     - Recurring meetings
     - One-time meetings
     - All-day events
   - Identify scheduling patterns:
     - Meeting frequency and timing
     - Typical meeting durations
     - Common meeting times
     - Buffer time between meetings
   - Analyze attendee patterns:
     - Internal vs external attendees
     - Team meeting patterns
     - Client meeting patterns
2. Store analysis in `.tmp/google_calendar/usage_patterns.json`

### Step 3: Identify Appointment Scheduling Features
1. Check for appointment scheduling setup (Calendly-like functionality):
   - Google Calendar appointment slots
   - Third-party booking integrations (Calendly, Cal.com, etc.)
   - Booking pages or links
   - Available time slots and preferences
2. Analyze appointment booking patterns:
   - How appointments are scheduled
   - Booking link usage
   - Appointment types (consultation, demo, follow-up, etc.)
   - Buffer time and preparation time
   - Cancellation and rescheduling policies
3. Identify scheduling preferences:
   - Working hours and availability
   - Time zone handling
   - Meeting location preferences (video, phone, in-person)
4. Store appointment data in `.tmp/google_calendar/appointment_scheduling.json`

### Step 4: Analyze Meeting Types and Norms
1. Categorize meeting types:
   - **Internal Meetings:**
     - Team standups or syncs
     - One-on-ones
     - Department meetings
     - All-hands or company meetings
     - Project planning sessions
   - **Client Calls:**
     - Sales calls and demos
     - Client consultations
     - Follow-up meetings
     - Support calls
     - Contract discussions
   - **Appointment Bookings:**
     - Scheduled via booking links
     - Recurring appointments
     - Consultation slots
2. Identify scheduling norms:
   - Response time expectations for meeting requests
   - How far in advance meetings are scheduled
   - Typical meeting durations by type
   - Buffer time between meetings
   - Preparation time expectations
   - Cancellation and rescheduling etiquette
3. Analyze meeting formats:
   - Video calls (Zoom, Google Meet, Teams, etc.)
   - Phone calls
   - In-person meetings
   - Hybrid meetings
4. Store meeting norms in `.tmp/google_calendar/meeting_norms.json`

### Step 5: Identify Calendar Features and Settings
1. Check calendar settings and features:
   - Working hours and availability
   - Time zone settings
   - Default meeting durations
   - Default video conferencing links
   - Notification preferences
   - Sharing and visibility settings
2. Identify shared calendars:
   - Team calendars
   - Resource calendars (rooms, equipment)
   - Department calendars
   - Company-wide calendars
3. Check for integrations:
   - Video conferencing (Google Meet, Zoom, etc.)
   - CRM integrations
   - Email integrations
   - Other tool integrations
4. Store feature data in `.tmp/google_calendar/features.json`

### Step 6: Summarize Calendar's Role
Based on analysis, determine:
1. Primary use cases:
   - Appointment scheduling (Calendly-like functionality)
   - Internal meeting coordination
   - Client call scheduling
   - Team coordination and availability
   - Resource booking
2. Google Calendar's role in company workflows:
   - How it integrates with other tools
   - When Calendar is preferred vs other scheduling methods
   - Key business functions supported
3. Scheduling culture:
   - How meetings are scheduled
   - Response time expectations
   - Meeting preparation practices
   - Time management approach

### Step 7: Create Onboarding Document
Generate a comprehensive onboarding document that includes:

#### A. Overview of Google Calendar's Role
- How the company uses Google Calendar
- Primary use cases identified (appointment scheduling, internal meetings, client calls, etc.)
- Google Calendar's place in the scheduling and coordination ecosystem
- When to use Calendar vs other tools (email, Slack, scheduling tools)
- Integration with other company tools

#### B. Scheduling Norms
Document the company's scheduling practices:

**Appointment Scheduling:**
- How appointments are booked (appointment slots, booking links, etc.)
- Available appointment types and durations
- How to set up or access booking pages
- Buffer time and preparation expectations
- Cancellation and rescheduling policies
- Time zone handling for external appointments

**Internal Meeting Scheduling:**
- How to schedule internal meetings
- Typical meeting durations by type
- Response time expectations
- How far in advance to schedule
- Buffer time between meetings
- Preparation time expectations

**Client Call Scheduling:**
- How to schedule client calls
- Best practices for client scheduling
- Meeting format preferences (video, phone, in-person)
- Preparation requirements
- Follow-up scheduling practices

**General Scheduling Practices:**
- Working hours and availability expectations
- Time blocking and calendar management
- Recurring meeting patterns
- All-day events and time off
- Meeting location preferences
- Video conferencing defaults

#### C. Key Features the Onboardee Will Use
Document important Calendar features:

**Appointment Scheduling Features:**
- Appointment slots (if used)
- Booking links and pages
- Available time management
- Automatic confirmation and reminders
- Integration with booking tools (if applicable)

**Meeting Management:**
- Creating and editing events
- Inviting attendees
- Setting meeting locations and video links
- Adding meeting descriptions and agendas
- Attaching files and documents
- Setting reminders and notifications

**Calendar Organization:**
- Multiple calendars and calendar switching
- Shared calendars (team, department, resources)
- Calendar subscriptions
- Color coding and organization
- Calendar visibility and sharing

**Availability Management:**
- Setting working hours
- Blocking time for focus work
- Out of office and time off
- Free/busy visibility
- Availability sharing

**Integration Features:**
- Video conferencing links (Google Meet, Zoom, etc.)
- Email integration
- CRM integration (if applicable)
- Other tool integrations

#### D. Tips on Using Google Calendar Effectively
Practical usage guide:

**Basic Navigation:**
- How to access Google Calendar
- Understanding the Calendar interface
- Switching between day, week, month views
- Using search functionality
- Navigating to specific dates

**Creating and Managing Events:**
- How to create new events
- Setting event titles and descriptions
- Adding attendees and managing invitations
- Setting event times and durations
- Adding locations (physical or video links)
- Setting reminders and notifications
- Adding attachments and links
- Making events recurring
- Editing and updating events
- Canceling or deleting events

**Scheduling Best Practices:**
- How to check availability before scheduling
- Using "Find a time" feature
- Sending meeting invitations
- Responding to meeting requests
- Proposing new times
- Handling meeting conflicts
- Setting appropriate meeting durations
- Adding buffer time between meetings

**Appointment Scheduling (Calendly-like):**
- How to access booking pages
- Setting up appointment slots (if applicable)
- Managing available times
- Understanding booking confirmations
- Handling appointment cancellations
- Preparing for scheduled appointments

**Internal Meetings:**
- Scheduling team meetings
- One-on-one scheduling
- Department or all-hands coordination
- Recurring meeting management
- Meeting preparation and agendas

**Client Calls:**
- Scheduling client calls
- Sending professional invitations
- Including meeting details and agendas
- Setting up video conferencing
- Managing client time zones
- Follow-up scheduling

**Calendar Organization:**
- Managing multiple calendars
- Using shared calendars
- Color coding events
- Organizing by project or client
- Using calendar subscriptions

**Time Management:**
- Time blocking for focus work
- Setting working hours
- Managing availability
- Handling time off and out of office
- Balancing meetings and work time

**Notifications and Reminders:**
- Setting up notifications
- Email vs in-app notifications
- Reminder timing and frequency
- Managing notification preferences

**Mobile Access:**
- Using Google Calendar mobile app
- Mobile-specific features
- Notifications on mobile
- Scheduling from mobile

**Keyboard Shortcuts:**
- Common shortcuts for efficiency (if commonly used)
- Quick actions and commands

**Troubleshooting:**
- Common issues and solutions
- Time zone problems
- Sync issues
- Permission problems

### Step 8: Deliver Output
Create the final deliverable:
- **Primary format**: Google Sheet or Google Doc (cloud-based, accessible to user)
- **Backup format**: Save markdown version in `.tmp/google_calendar_onboarding_guide.md`
- Include all sections from Step 7
- Format should be clear, scannable, and actionable
- Include visual descriptions or examples where helpful
- Provide links to booking pages or resources (if applicable)

## Outputs

### Primary Deliverable
- **Google Sheet/Doc**: "Google Calendar Onboarding Guide - [Employee Name/Date]"
  - Contains all sections: Overview, Scheduling Norms, Key Features, Usage Tips
  - Formatted for easy reading and reference
  - Shareable link provided to user
  - Links to booking pages or resources (where appropriate)

### Intermediate Files (in `.tmp/`)
- `google_calendar/calendar_list.json` - List of accessible calendars with metadata
- `google_calendar/usage_patterns.json` - Analysis of calendar usage patterns
- `google_calendar/appointment_scheduling.json` - Appointment scheduling setup and patterns
- `google_calendar/meeting_norms.json` - Identified scheduling norms and practices
- `google_calendar/features.json` - Calendar features and settings
- `google_calendar/events_sample.json` - Sample event data (anonymized, for pattern analysis)
- `google_calendar_onboarding_guide.md` - Markdown version of the guide

## Edge Cases

### API and Authentication
- **MCP server unavailable**: Fall back to direct Google Calendar API client
- **OAuth token expiration**: Log error, prompt user to refresh token
- **Insufficient permissions**: Identify which calendars are inaccessible, note in output
- **Rate limiting**: Google Calendar API has quotas, implement exponential backoff
- **Large event volumes**: Sample events if calendar has >10,000 events in timeframe

### Data Quality
- **Empty or minimal calendars**: Note in output, still include if potentially important
- **Very active calendars**: Sample events or focus on patterns rather than individual events
- **Private events**: Respect privacy, only analyze metadata (times, types) not content
- **Deleted or canceled events**: Handle gracefully, focus on active events

### Analysis Challenges
- **Ambiguous meeting types**: Use attendee domains, titles, and patterns to infer
- **Multiple purposes per event**: Categorize by primary purpose
- **No clear patterns**: Document general observations, note variability
- **Personal vs business events**: Focus on business-related, filter personal if possible

### Privacy and Security
- **Event content**: Don't include actual event descriptions or sensitive details in final deliverable
- **Attendee information**: Anonymize or aggregate attendee data
- **Access limitations**: Only analyze calendars the API token is authorized for
- **Confidential meetings**: Respect privacy, focus on patterns not specific meeting content

### Output Formatting
- **Many calendars**: Organize by type, use clear headings and hierarchy
- **Complex scheduling norms**: Use clear sections, bullet points, and examples
- **Long document**: Break into logical sections, use table of contents
- **Missing data**: Clearly indicate when information is unavailable or requires additional permissions

## Success Criteria
- Onboarding guide is comprehensive yet concise (readable in 15-20 minutes)
- Calendar's role in the company is clearly explained
- Scheduling norms are identified and documented with examples
- Appointment scheduling features are clearly explained
- Usage tips are practical and actionable
- Output is accessible (cloud-based deliverable)
- Guide helps new employee understand how to schedule meetings and appointments effectively

## Notes

### Google Calendar API Constraints
- **Quotas**: Google Calendar API has daily quotas (varies by project type)
- **Scopes required**: `https://www.googleapis.com/auth/calendar.readonly` for reading events
- **Pagination**: Use page tokens for large result sets
- **Event format**: Events are in iCal format, may need parsing
- **Time zones**: Handle time zone conversions carefully
- **Recurring events**: Recurring events require special handling

### Analysis Approach
- Focus on patterns and structure, not individual event content
- Look for recurring themes: meeting types, scheduling patterns, attendee types
- Use event metadata (times, attendees, titles) to infer usage patterns
- Consider event frequency and timing to understand scheduling culture
- Sample events rather than analyzing every single one for large calendars

### Privacy and Security
- Only access calendars the API token is authorized for
- Don't store or share actual event content in final deliverable
- Aggregate and anonymize data in summaries
- Respect calendar privacy and company policies
- Consider using event metadata (times, types, attendee counts) more than content

### MCP Integration
- If MCP Google Calendar server is available, prefer MCP methods over direct API calls
- Document which data sources were used (MCP vs direct API)
- Handle MCP server errors gracefully with fallback to direct API

## Self-Annealing Notes
- If API quotas are consistently hit, consider implementing more aggressive sampling or caching
- If analysis misses important patterns, update categorization logic
- If output format doesn't work well, adjust template based on user feedback
- Document any company-specific scheduling practices discovered for future onboarding tasks
- If appointment scheduling uses external tools (Calendly, etc.), document integration patterns
- Track which features are most useful to new employees for future prioritization
- If time zone handling is complex, provide detailed time zone guidance
- If booking links are common, document how to access and use them
- If shared calendars are heavily used, provide detailed shared calendar guidance
