"""
Google Calendar Analyzer - Layer 3 Execution Script
Analyzes Google Calendar usage, identifies client calls, team meetings, appointment scheduling.
Summarizes key use cases and provides high-level overview of Calendar's role and scheduling norms.
"""

import os
import json
import sys
from typing import Dict, List, Optional, Any
from pathlib import Path
from collections import Counter
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import Google API client
try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_API_AVAILABLE = True
except ImportError:
    GOOGLE_API_AVAILABLE = False

# Try to import requests for API calls
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


class GoogleCalendarAnalyzer:
    """Analyze Google Calendar usage and identify use cases."""
    
    def __init__(self, credentials_path: Optional[str] = None, token_path: Optional[str] = None, mcp_available: bool = False):
        self.credentials_path = credentials_path or os.getenv('GOOGLE_CREDENTIALS_PATH')
        self.token_path = token_path or os.getenv('GOOGLE_TOKEN_PATH')
        self.tmp_dir = Path(__file__).parent.parent / ".tmp" / "google_calendar"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self.mcp_available = mcp_available
        self.service = None
        
        # Keywords for identifying meeting types
        self.client_keywords = ['client', 'customer', 'prospect', 'demo', 'sales call', 'consultation']
        self.team_keywords = ['team', 'standup', 'sync', 'meeting', 'all hands', 'department']
        self.appointment_keywords = ['appointment', 'booking', 'schedule', 'slot', 'consultation']
        
        # Initialize Google Calendar API service if credentials available
        if not mcp_available and GOOGLE_API_AVAILABLE:
            self._initialize_service()
    
    def _initialize_service(self):
        """Initialize Google Calendar API service."""
        if not GOOGLE_API_AVAILABLE:
            return
        
        try:
            # Try service account first
            if self.credentials_path and os.path.exists(self.credentials_path):
                creds = service_account.Credentials.from_service_account_file(
                    self.credentials_path,
                    scopes=['https://www.googleapis.com/auth/calendar.readonly']
                )
                self.service = build('calendar', 'v3', credentials=creds)
            # Try OAuth token
            elif self.token_path and os.path.exists(self.token_path):
                with open(self.token_path, 'r') as f:
                    token_data = json.load(f)
                creds = Credentials.from_authorized_user_info(token_data)
                self.service = build('calendar', 'v3', credentials=creds)
            # Try environment variable for credentials JSON
            elif os.getenv('GOOGLE_CREDENTIALS_JSON'):
                creds_info = json.loads(os.getenv('GOOGLE_CREDENTIALS_JSON'))
                creds = service_account.Credentials.from_service_account_info(
                    creds_info,
                    scopes=['https://www.googleapis.com/auth/calendar.readonly']
                )
                self.service = build('calendar', 'v3', credentials=creds)
        except Exception as e:
            print(f"Warning: Could not initialize Google Calendar API: {e}", file=sys.stderr)
            self.service = None
    
    def _fetch_via_mcp(self, resource_type: str, resource_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Fetch data via MCP if available."""
        if not self.mcp_available:
            return None
        
        # This would use MCP SDK in a real implementation
        # For now, return None to fall back to direct API
        # In production, this would call MCP server methods
        return None
    
    def get_calendar_info(self, calendar_id: str) -> Dict[str, Any]:
        """Get information about a calendar."""
        # Try MCP first if available
        if self.mcp_available:
            mcp_result = self._fetch_via_mcp('calendar', calendar_id)
            if mcp_result:
                return mcp_result
        
        # Fall back to direct API
        if not self.service:
            return {'error': 'Google Calendar API service not initialized'}
        
        try:
            calendar = self.service.calendars().get(calendarId=calendar_id).execute()
            
            # Store calendar info
            calendar_file = self.tmp_dir / f"calendar_{calendar_id}.json"
            with open(calendar_file, 'w') as f:
                json.dump(calendar, f, indent=2)
            
            return calendar
        except HttpError as e:
            return {'error': f'Google Calendar API error: {str(e)}'}
        except Exception as e:
            return {'error': f'Error fetching calendar: {str(e)}'}
    
    def get_events(self, calendar_id: str, days: int = 90, max_results: int = 2500) -> List[Dict[str, Any]]:
        """Get events from a calendar."""
        if not self.service:
            return []
        
        try:
            # Calculate time range
            time_min = datetime.utcnow() - timedelta(days=days)
            time_max = datetime.utcnow() + timedelta(days=30)  # Also get future events
            
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=time_min.isoformat() + 'Z',
                timeMax=time_max.isoformat() + 'Z',
                maxResults=max_results,
                singleEvents=False,  # Include recurring events
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            # Store events for reference
            events_file = self.tmp_dir / f"events_{calendar_id}.json"
            with open(events_file, 'w') as f:
                json.dump(events, f, indent=2)
            
            return events
        except HttpError as e:
            return []
        except Exception as e:
            return []
    
    def categorize_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Categorize an event by type."""
        summary = event.get('summary', '').lower()
        description = event.get('description', '').lower()
        all_text = summary + ' ' + description
        
        # Check for client calls
        is_client = any(keyword in all_text for keyword in self.client_keywords)
        
        # Check for team meetings
        is_team = any(keyword in all_text for keyword in self.team_keywords)
        
        # Check for appointments
        is_appointment = any(keyword in all_text for keyword in self.appointment_keywords)
        
        # Determine primary category
        if is_client:
            category = 'Client Call'
        elif is_appointment:
            category = 'Appointment'
        elif is_team:
            category = 'Team Meeting'
        else:
            category = 'Other'
        
        # Check if recurring
        is_recurring = 'recurringEventId' in event or 'recurrence' in event
        
        # Get attendees
        attendees = event.get('attendees', [])
        internal_attendees = [a for a in attendees if a.get('self', False) or '@' in a.get('email', '')]
        external_attendees = [a for a in attendees if not a.get('self', False) and '@' in a.get('email', '')]
        
        # Determine if external (has external attendees)
        has_external = len(external_attendees) > 0
        
        return {
            'category': category,
            'is_client': is_client,
            'is_team': is_team,
            'is_appointment': is_appointment,
            'is_recurring': is_recurring,
            'has_external': has_external,
            'attendee_count': len(attendees),
            'internal_count': len(internal_attendees),
            'external_count': len(external_attendees)
        }
    
    def analyze_events(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze events to identify patterns."""
        if not events:
            return {
                'total_events': 0,
                'categories': {},
                'recurring_count': 0,
                'client_calls_count': 0,
                'team_meetings_count': 0,
                'appointments_count': 0,
                'external_events_count': 0,
                'common_times': [],
                'common_durations': []
            }
        
        categories = Counter()
        recurring_count = 0
        client_calls_count = 0
        team_meetings_count = 0
        appointments_count = 0
        external_events_count = 0
        durations = []
        start_times = []
        
        for event in events:
            categorization = self.categorize_event(event)
            
            categories[categorization['category']] += 1
            
            if categorization['is_recurring']:
                recurring_count += 1
            
            if categorization['is_client']:
                client_calls_count += 1
            
            if categorization['is_team']:
                team_meetings_count += 1
            
            if categorization['is_appointment']:
                appointments_count += 1
            
            if categorization['has_external']:
                external_events_count += 1
            
            # Calculate duration
            start = event.get('start', {}).get('dateTime') or event.get('start', {}).get('date')
            end = event.get('end', {}).get('dateTime') or event.get('end', {}).get('date')
            
            if start and end:
                try:
                    if 'T' in start:
                        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                        end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
                    else:
                        start_dt = datetime.fromisoformat(start)
                        end_dt = datetime.fromisoformat(end)
                    
                    duration = (end_dt - start_dt).total_seconds() / 60  # minutes
                    durations.append(duration)
                    
                    # Extract hour for common times
                    hour = start_dt.hour
                    start_times.append(hour)
                except:
                    pass
        
        # Find common durations
        duration_counts = Counter([int(d // 15) * 15 for d in durations])  # Round to 15-minute intervals
        common_durations = [f"{int(d)} min" for d, count in duration_counts.most_common(5)]
        
        # Find common times
        time_counts = Counter(start_times)
        common_times = [f"{h}:00" for h, count in time_counts.most_common(5)]
        
        return {
            'total_events': len(events),
            'categories': dict(categories),
            'recurring_count': recurring_count,
            'client_calls_count': client_calls_count,
            'team_meetings_count': team_meetings_count,
            'appointments_count': appointments_count,
            'external_events_count': external_events_count,
            'common_times': common_times,
            'common_durations': common_durations,
            'avg_duration_minutes': sum(durations) / len(durations) if durations else 0
        }
    
    def identify_scheduling_norms(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Identify scheduling norms from events."""
        if not events:
            return {
                'typical_duration': 'Unknown',
                'common_times': [],
                'buffer_time': 'Unknown',
                'recurring_patterns': []
            }
        
        # Analyze durations
        durations = []
        for event in events:
            start = event.get('start', {}).get('dateTime') or event.get('start', {}).get('date')
            end = event.get('end', {}).get('dateTime') or event.get('end', {}).get('date')
            
            if start and end:
                try:
                    if 'T' in start:
                        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                        end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
                    else:
                        start_dt = datetime.fromisoformat(start)
                        end_dt = datetime.fromisoformat(end)
                    
                    duration = (end_dt - start_dt).total_seconds() / 60
                    durations.append(duration)
                except:
                    pass
        
        # Find most common duration
        if durations:
            duration_counts = Counter([int(d // 15) * 15 for d in durations])
            most_common_duration = duration_counts.most_common(1)[0][0]
            typical_duration = f"{int(most_common_duration)} minutes"
        else:
            typical_duration = 'Unknown'
        
        # Analyze recurring patterns
        recurring_events = [e for e in events if 'recurrence' in e or 'recurringEventId' in e]
        recurring_patterns = []
        for event in recurring_events[:10]:  # Sample first 10
            if 'recurrence' in event:
                recurrence = event['recurrence']
                if 'RRULE' in recurrence[0] if recurrence else False:
                    rrule = recurrence[0]
                    if 'FREQ=WEEKLY' in rrule:
                        recurring_patterns.append('Weekly')
                    elif 'FREQ=DAILY' in rrule:
                        recurring_patterns.append('Daily')
                    elif 'FREQ=MONTHLY' in rrule:
                        recurring_patterns.append('Monthly')
        
        pattern_counts = Counter(recurring_patterns)
        common_patterns = [p for p, count in pattern_counts.most_common(5)]
        
        return {
            'typical_duration': typical_duration,
            'common_times': self.analyze_events(events).get('common_times', []),
            'buffer_time': 'Unknown',  # Would need to analyze gaps between events
            'recurring_patterns': common_patterns
        }
    
    def analyze_calendar(self, calendar_id: str, days: int = 90) -> Dict[str, Any]:
        """Analyze a calendar."""
        # Get calendar info
        calendar_info = self.get_calendar_info(calendar_id)
        
        if 'error' in calendar_info:
            return {
                'status': 'error',
                'calendar_id': calendar_id,
                'error': calendar_info['error']
            }
        
        calendar_name = calendar_info.get('summary', '')
        calendar_description = calendar_info.get('description', '')
        
        # Get events
        events = self.get_events(calendar_id, days=days)
        
        # Analyze events
        event_analysis = self.analyze_events(events)
        
        # Identify scheduling norms
        scheduling_norms = self.identify_scheduling_norms(events)
        
        # Determine primary use cases
        use_cases = []
        if event_analysis['client_calls_count'] > 0:
            use_cases.append('Client Calls')
        if event_analysis['team_meetings_count'] > 0:
            use_cases.append('Team Meetings')
        if event_analysis['appointments_count'] > 0:
            use_cases.append('Appointment Scheduling')
        if event_analysis['recurring_count'] > 0:
            use_cases.append('Recurring Meetings')
        
        # Generate summary
        summary = self._generate_summary(
            calendar_info,
            event_analysis,
            scheduling_norms,
            use_cases
        )
        
        return {
            'status': 'success',
            'calendar': {
                'id': calendar_id,
                'name': calendar_name,
                'description': calendar_description
            },
            'event_analysis': event_analysis,
            'scheduling_norms': scheduling_norms,
            'use_cases': use_cases,
            'summary': summary
        }
    
    def _generate_summary(self, calendar_info: Dict[str, Any], event_analysis: Dict[str, Any],
                         scheduling_norms: Dict[str, Any], use_cases: List[str]) -> Dict[str, Any]:
        """Generate high-level summary."""
        calendar_name = calendar_info.get('summary', 'Calendar')
        
        # Generate text summary
        summary_text = f"Google Calendar Overview: {calendar_name}\n\n"
        summary_text += f"Total Events Analyzed: {event_analysis['total_events']}\n\n"
        
        if use_cases:
            summary_text += "Primary Use Cases:\n"
            for use_case in use_cases:
                summary_text += f"- {use_case}\n"
            summary_text += "\n"
        
        if event_analysis['client_calls_count'] > 0:
            summary_text += f"Client Calls: {event_analysis['client_calls_count']} events\n"
        if event_analysis['team_meetings_count'] > 0:
            summary_text += f"Team Meetings: {event_analysis['team_meetings_count']} events\n"
        if event_analysis['appointments_count'] > 0:
            summary_text += f"Appointments: {event_analysis['appointments_count']} events\n"
        if event_analysis['recurring_count'] > 0:
            summary_text += f"Recurring Meetings: {event_analysis['recurring_count']} events\n"
        summary_text += "\n"
        
        if scheduling_norms['typical_duration'] != 'Unknown':
            summary_text += f"Typical Meeting Duration: {scheduling_norms['typical_duration']}\n"
        
        if scheduling_norms['common_times']:
            summary_text += f"Common Meeting Times: {', '.join(scheduling_norms['common_times'][:3])}\n"
        
        if scheduling_norms['recurring_patterns']:
            summary_text += f"Recurring Patterns: {', '.join(scheduling_norms['recurring_patterns'][:3])}\n"
        
        summary_text += "\n"
        summary_text += "Calendar's Role:\n"
        summary_text += "- Scheduling and coordinating meetings\n"
        if 'Client Calls' in use_cases:
            summary_text += "- Managing client calls and external meetings\n"
        if 'Team Meetings' in use_cases:
            summary_text += "- Organizing team meetings and syncs\n"
        if 'Appointment Scheduling' in use_cases:
            summary_text += "- Booking appointments and consultations\n"
        if 'Recurring Meetings' in use_cases:
            summary_text += "- Maintaining recurring meeting schedules\n"
        
        return {
            'calendar_name': calendar_name,
            'total_events': event_analysis['total_events'],
            'use_cases': use_cases,
            'event_counts': {
                'client_calls': event_analysis['client_calls_count'],
                'team_meetings': event_analysis['team_meetings_count'],
                'appointments': event_analysis['appointments_count'],
                'recurring': event_analysis['recurring_count']
            },
            'scheduling_norms': scheduling_norms,
            'text_summary': summary_text
        }


def main():
    """Main entry point for the script."""
    try:
        # Read inputs from stdin
        if not sys.stdin.isatty():
            input_data = json.load(sys.stdin)
        else:
            input_data = {}
        
        # Get calendar ID
        calendar_id = input_data.get('calendar_id') or input_data.get('calendar_ids', [])
        
        if isinstance(calendar_id, list):
            calendar_id = calendar_id[0] if calendar_id else None
        
        if not calendar_id:
            result = {
                'status': 'error',
                'error': 'calendar_id required in input'
            }
            print(json.dumps(result))
            sys.exit(1)
        
        # Get days parameter
        days = input_data.get('days', 90)
        
        # Get credentials
        credentials_path = input_data.get('GOOGLE_CREDENTIALS_PATH') or os.getenv('GOOGLE_CREDENTIALS_PATH')
        token_path = input_data.get('GOOGLE_TOKEN_PATH') or os.getenv('GOOGLE_TOKEN_PATH')
        mcp_available = input_data.get('mcp_available', False)
        
        # Initialize analyzer
        analyzer = GoogleCalendarAnalyzer(
            credentials_path=credentials_path,
            token_path=token_path,
            mcp_available=mcp_available
        )
        
        # Analyze calendar
        result = analyzer.analyze_calendar(calendar_id, days=days)
        
        # Output results
        print(json.dumps(result, indent=2))
        
        return result
    
    except json.JSONDecodeError as e:
        error_result = {
            'status': 'error',
            'error': f'Invalid JSON input: {str(e)}'
        }
        print(json.dumps(error_result))
        sys.exit(1)
    
    except Exception as e:
        error_result = {
            'status': 'error',
            'error': str(e),
            'error_type': type(e).__name__
        }
        print(json.dumps(error_result))
        sys.exit(1)


if __name__ == "__main__":
    main()
