"""
Google Sheets Analyzer - Layer 3 Execution Script
Analyzes Google Sheets, identifies key sheets relevant to sales or onboarding.
Summarizes their purpose and provides high-level overview.
"""

import os
import json
import sys
from typing import Dict, List, Optional, Any
from pathlib import Path
from collections import Counter
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import requests for API calls
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

# Try to import Google API client
try:
    from google.oauth2.credentials import Credentials
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_API_AVAILABLE = True
except ImportError:
    GOOGLE_API_AVAILABLE = False


class GoogleSheetsAnalyzer:
    """Analyze Google Sheets and identify sales-relevant sheets."""
    
    def __init__(self, credentials_path: Optional[str] = None, token_path: Optional[str] = None, mcp_available: bool = False):
        self.credentials_path = credentials_path or os.getenv('GOOGLE_CREDENTIALS_PATH')
        self.token_path = token_path or os.getenv('GOOGLE_TOKEN_PATH')
        self.tmp_dir = Path(__file__).parent.parent / ".tmp" / "google_sheets"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self.mcp_available = mcp_available
        self.service = None
        
        # Sales-related keywords for identifying sales sheets
        self.sales_keywords = [
            'sales', 'revenue', 'deals', 'accounts', 'clients', 'customers',
            'pipeline', 'leads', 'prospects', 'opportunities', 'quotes',
            'invoices', 'contracts', 'demo', 'meeting', 'call', 'close',
            'territory', 'account manager', 'account executive', 'sdr', 'bdr',
            'crm', 'forecast', 'booking', 'renewal', 'onboard', 'onboarding'
        ]
        
        # Initialize Google Sheets API service if credentials available
        if not mcp_available and GOOGLE_API_AVAILABLE:
            self._initialize_service()
    
    def _initialize_service(self):
        """Initialize Google Sheets API service."""
        if not GOOGLE_API_AVAILABLE:
            return
        
        try:
            # Try service account first
            if self.credentials_path and os.path.exists(self.credentials_path):
                creds = service_account.Credentials.from_service_account_file(
                    self.credentials_path,
                    scopes=['https://www.googleapis.com/auth/spreadsheets.readonly']
                )
                self.service = build('sheets', 'v4', credentials=creds)
            # Try OAuth token
            elif self.token_path and os.path.exists(self.token_path):
                with open(self.token_path, 'r') as f:
                    token_data = json.load(f)
                creds = Credentials.from_authorized_user_info(token_data)
                self.service = build('sheets', 'v4', credentials=creds)
            # Try environment variable for credentials JSON
            elif os.getenv('GOOGLE_CREDENTIALS_JSON'):
                creds_info = json.loads(os.getenv('GOOGLE_CREDENTIALS_JSON'))
                creds = service_account.Credentials.from_service_account_info(
                    creds_info,
                    scopes=['https://www.googleapis.com/auth/spreadsheets.readonly']
                )
                self.service = build('sheets', 'v4', credentials=creds)
        except Exception as e:
            print(f"Warning: Could not initialize Google Sheets API: {e}", file=sys.stderr)
            self.service = None
    
    def _fetch_via_mcp(self, resource_type: str, resource_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Fetch data via MCP if available."""
        if not self.mcp_available:
            return None
        
        # This would use MCP SDK in a real implementation
        # For now, return None to fall back to direct API
        # In production, this would call MCP server methods
        return None
    
    def get_spreadsheet_info(self, spreadsheet_id: str) -> Dict[str, Any]:
        """Get information about a spreadsheet."""
        # Try MCP first if available
        if self.mcp_available:
            mcp_result = self._fetch_via_mcp('spreadsheet', spreadsheet_id)
            if mcp_result:
                return mcp_result
        
        # Fall back to direct API
        if not self.service:
            return {'error': 'Google Sheets API service not initialized'}
        
        try:
            spreadsheet = self.service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
            
            # Store spreadsheet info
            spreadsheet_file = self.tmp_dir / f"spreadsheet_{spreadsheet_id}.json"
            with open(spreadsheet_file, 'w') as f:
                json.dump(spreadsheet, f, indent=2)
            
            return spreadsheet
        except HttpError as e:
            return {'error': f'Google Sheets API error: {str(e)}'}
        except Exception as e:
            return {'error': f'Error fetching spreadsheet: {str(e)}'}
    
    def get_sheet_data(self, spreadsheet_id: str, sheet_name: str, range_name: Optional[str] = None) -> Dict[str, Any]:
        """Get data from a specific sheet."""
        if not self.service:
            return {'error': 'Google Sheets API service not initialized'}
        
        try:
            # Construct range
            if range_name:
                full_range = f"{sheet_name}!{range_name}"
            else:
                full_range = sheet_name
            
            result = self.service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id,
                range=full_range
            ).execute()
            
            return result
        except HttpError as e:
            return {'error': f'Google Sheets API error: {str(e)}'}
        except Exception as e:
            return {'error': f'Error fetching sheet data: {str(e)}'}
    
    def analyze_sheet_structure(self, spreadsheet_id: str, sheet_name: str) -> Dict[str, Any]:
        """Analyze the structure of a sheet."""
        # Get first few rows to understand structure
        data_result = self.get_sheet_data(spreadsheet_id, sheet_name, 'A1:Z20')
        
        if 'error' in data_result:
            return data_result
        
        values = data_result.get('values', [])
        
        if not values:
            return {
                'name': sheet_name,
                'row_count': 0,
                'column_count': 0,
                'has_headers': False,
                'headers': [],
                'sample_rows': 0
            }
        
        # Identify headers (usually first row)
        headers = values[0] if values else []
        has_headers = len(headers) > 0 and any(h for h in headers if h and str(h).strip())
        
        # Count non-empty rows
        non_empty_rows = [row for row in values if any(cell for cell in row if cell and str(cell).strip())]
        
        # Get column count
        max_cols = max(len(row) for row in values) if values else 0
        
        # Analyze data types in columns
        column_types = []
        if len(values) > 1:
            for col_idx in range(min(max_cols, 10)):  # Analyze first 10 columns
                col_data = [row[col_idx] if col_idx < len(row) else '' for row in values[1:6]]  # First 5 data rows
                types = []
                for cell in col_data:
                    if not cell:
                        continue
                    cell_str = str(cell).strip()
                    if cell_str.replace('.', '').replace('-', '').isdigit():
                        types.append('number')
                    elif cell_str.lower() in ['true', 'false', 'yes', 'no']:
                        types.append('boolean')
                    else:
                        types.append('text')
                column_types.append({
                    'index': col_idx,
                    'header': headers[col_idx] if col_idx < len(headers) else f'Column {col_idx + 1}',
                    'primary_type': max(set(types), key=types.count) if types else 'text'
                })
        
        return {
            'name': sheet_name,
            'row_count': len(non_empty_rows),
            'column_count': max_cols,
            'has_headers': has_headers,
            'headers': headers[:20],  # First 20 headers
            'column_types': column_types,
            'sample_rows': min(len(values), 20)
        }
    
    def is_sales_relevant(self, name: str, description: str = '') -> Dict[str, Any]:
        """Determine if a sheet is relevant to sales or onboarding."""
        text = (name + ' ' + description).lower()
        relevance_score = 0
        matched_keywords = []
        
        for keyword in self.sales_keywords:
            if keyword in text:
                relevance_score += 2
                matched_keywords.append(keyword)
        
        if relevance_score >= 6:
            relevance = 'high'
        elif relevance_score >= 3:
            relevance = 'medium'
        elif relevance_score >= 1:
            relevance = 'low'
        else:
            relevance = 'none'
        
        return {
            'relevance': relevance,
            'score': relevance_score,
            'matched_keywords': matched_keywords
        }
    
    def infer_sheet_purpose(self, sheet_name: str, headers: List[str], column_types: List[Dict[str, Any]]) -> str:
        """Infer the purpose of a sheet based on name, headers, and structure."""
        name_lower = sheet_name.lower()
        headers_lower = [h.lower() if h else '' for h in headers]
        all_text = ' '.join([name_lower] + headers_lower)
        
        # Sales pipeline tracking
        if any(word in all_text for word in ['pipeline', 'deal', 'opportunity', 'stage', 'close']):
            return 'Sales Pipeline Tracking'
        
        # Client/Customer information
        if any(word in all_text for word in ['client', 'customer', 'account', 'contact', 'company']):
            return 'Client Information'
        
        # Timeline/Project tracking
        if any(word in all_text for word in ['timeline', 'project', 'task', 'milestone', 'gantt', 'schedule']):
            return 'Project Timeline'
        
        # Revenue/Financial tracking
        if any(word in all_text for word in ['revenue', 'sales', 'revenue', 'forecast', 'quota']):
            return 'Revenue Tracking'
        
        # Onboarding tracking
        if any(word in all_text for word in ['onboard', 'onboarding', 'new hire', 'employee', 'checklist']):
            return 'Onboarding Tracking'
        
        # Reporting/Analytics
        if any(word in all_text for word in ['report', 'dashboard', 'analytics', 'kpi', 'metric']):
            return 'Reporting & Analytics'
        
        # Data collection
        if any(word in all_text for word in ['form', 'survey', 'input', 'collection']):
            return 'Data Collection'
        
        # Check column types for clues
        if any(ct['primary_type'] == 'number' for ct in column_types):
            if any('date' in h.lower() or 'time' in h.lower() for h in headers):
                return 'Time-based Data'
        
        return 'General Data'
    
    def analyze_sheet(self, spreadsheet_id: str, sheet_name: str) -> Dict[str, Any]:
        """Analyze a single sheet."""
        # Get sheet structure
        structure = self.analyze_sheet_structure(spreadsheet_id, sheet_name)
        
        if 'error' in structure:
            return structure
        
        # Check sales relevance
        sales_relevance = self.is_sales_relevant(sheet_name)
        
        # Infer purpose
        purpose = self.infer_sheet_purpose(
            sheet_name,
            structure.get('headers', []),
            structure.get('column_types', [])
        )
        
        # Identify key fields (sales-relevant headers)
        key_fields = []
        for header in structure.get('headers', [])[:20]:
            if header:
                field_relevance = self.is_sales_relevant(str(header))
                if field_relevance['relevance'] in ['high', 'medium']:
                    key_fields.append({
                        'name': header,
                        'relevance': field_relevance['relevance']
                    })
        
        # Determine usage level
        row_count = structure.get('row_count', 0)
        if row_count > 1000:
            usage_level = 'very_high'
        elif row_count > 500:
            usage_level = 'high'
        elif row_count > 100:
            usage_level = 'medium'
        else:
            usage_level = 'low'
        
        return {
            'status': 'success',
            'name': sheet_name,
            'sales_relevance': sales_relevance,
            'purpose': purpose,
            'row_count': row_count,
            'column_count': structure.get('column_count', 0),
            'has_headers': structure.get('has_headers', False),
            'headers': structure.get('headers', [])[:15],  # First 15 headers
            'key_fields': key_fields[:10],  # Top 10 key fields
            'usage_level': usage_level
        }
    
    def analyze_spreadsheet(self, spreadsheet_id: str) -> Dict[str, Any]:
        """Analyze a spreadsheet and all its sheets."""
        # Get spreadsheet info
        spreadsheet_info = self.get_spreadsheet_info(spreadsheet_id)
        
        if 'error' in spreadsheet_info:
            return {
                'status': 'error',
                'spreadsheet_id': spreadsheet_id,
                'error': spreadsheet_info['error']
            }
        
        # Extract sheet names
        sheets = spreadsheet_info.get('sheets', [])
        sheet_names = [sheet['properties']['title'] for sheet in sheets]
        
        if not sheet_names:
            return {
                'status': 'error',
                'spreadsheet_id': spreadsheet_id,
                'error': 'No sheets found in spreadsheet'
            }
        
        # Analyze each sheet
        analyzed_sheets = []
        sales_sheets = []
        purpose_counts = Counter()
        
        for sheet_name in sheet_names:
            try:
                analyzed = self.analyze_sheet(spreadsheet_id, sheet_name)
                
                if analyzed.get('status') == 'success':
                    analyzed_sheets.append(analyzed)
                    
                    # Track sales-relevant sheets
                    relevance = analyzed.get('sales_relevance', {}).get('relevance', 'none')
                    if relevance in ['high', 'medium']:
                        sales_sheets.append({
                            'name': analyzed['name'],
                            'purpose': analyzed.get('purpose', ''),
                            'relevance': relevance,
                            'row_count': analyzed.get('row_count', 0),
                            'key_fields': [f['name'] for f in analyzed.get('key_fields', [])[:5]]
                        })
                    
                    # Count purposes
                    purpose = analyzed.get('purpose', 'Unknown')
                    purpose_counts[purpose] += 1
            
            except Exception as e:
                analyzed_sheets.append({
                    'status': 'error',
                    'name': sheet_name,
                    'error': str(e)
                })
        
        # Generate summary
        summary = self._generate_summary(
            spreadsheet_info,
            analyzed_sheets,
            sales_sheets,
            purpose_counts
        )
        
        # Store full analysis
        analysis_file = self.tmp_dir / f"analysis_{spreadsheet_id}.json"
        with open(analysis_file, 'w') as f:
            json.dump({
                'spreadsheet_info': spreadsheet_info,
                'sheets': analyzed_sheets,
                'sales_sheets': sales_sheets,
                'summary': summary
            }, f, indent=2)
        
        return {
            'status': 'success',
            'spreadsheet': {
                'id': spreadsheet_id,
                'title': spreadsheet_info.get('properties', {}).get('title', ''),
                'sheet_count': len(sheet_names)
            },
            'total_sheets': len(sheet_names),
            'analyzed_sheets': len([s for s in analyzed_sheets if s.get('status') == 'success']),
            'sales_sheets': sales_sheets,
            'all_sheets': analyzed_sheets,
            'summary': summary
        }
    
    def _generate_summary(self, spreadsheet_info: Dict[str, Any], sheets: List[Dict[str, Any]], 
                         sales_sheets: List[Dict[str, Any]], purpose_counts: Counter) -> Dict[str, Any]:
        """Generate high-level summary."""
        spreadsheet_title = spreadsheet_info.get('properties', {}).get('title', 'Spreadsheet')
        successful_sheets = [s for s in sheets if s.get('status') == 'success']
        
        # Most used sheets (by row count)
        sheet_usage = sorted(
            [s for s in successful_sheets if 'row_count' in s],
            key=lambda x: x.get('row_count', 0),
            reverse=True
        )
        most_used_sheets = [s['name'] for s in sheet_usage[:10]]
        
        # Most common purposes
        most_common_purposes = [purpose for purpose, count in purpose_counts.most_common(10)]
        
        # Key sheets (sales-relevant or high usage)
        key_sheets = []
        for sheet in successful_sheets:
            relevance = sheet.get('sales_relevance', {}).get('relevance', 'none')
            usage = sheet.get('usage_level', 'low')
            
            if relevance in ['high', 'medium'] or usage in ['high', 'very_high']:
                key_sheets.append({
                    'name': sheet.get('name', ''),
                    'purpose': sheet.get('purpose', ''),
                    'relevance': relevance,
                    'usage': usage,
                    'row_count': sheet.get('row_count', 0),
                    'key_fields': [f['name'] for f in sheet.get('key_fields', [])[:5]]
                })
        
        # Generate text summary
        summary_text = f"Google Sheets Overview: {spreadsheet_title}\n\n"
        summary_text += f"Total Sheets: {len(successful_sheets)}\n"
        summary_text += f"Sales-Relevant Sheets: {len(sales_sheets)}\n\n"
        
        if sales_sheets:
            summary_text += "Key Sales Sheets:\n"
            for sheet in sales_sheets[:5]:
                summary_text += f"- {sheet['name']} ({sheet['purpose']}, {sheet['row_count']} rows)\n"
            summary_text += "\n"
        
        if most_used_sheets:
            summary_text += "Most Used Sheets:\n"
            for sheet_name in most_used_sheets[:5]:
                summary_text += f"- {sheet_name}\n"
            summary_text += "\n"
        
        if most_common_purposes:
            summary_text += "Primary Purposes:\n"
            for purpose in most_common_purposes[:5]:
                count = purpose_counts[purpose]
                summary_text += f"- {purpose} ({count} sheet{'s' if count > 1 else ''})\n"
            summary_text += "\n"
        
        summary_text += "Google Sheets is used for:\n"
        if 'Sales Pipeline Tracking' in most_common_purposes:
            summary_text += "- Tracking sales pipelines and deals\n"
        if 'Client Information' in most_common_purposes:
            summary_text += "- Managing client and customer data\n"
        if 'Project Timeline' in most_common_purposes:
            summary_text += "- Project timelines and task tracking\n"
        if 'Revenue Tracking' in most_common_purposes:
            summary_text += "- Revenue and sales forecasting\n"
        if 'Onboarding Tracking' in most_common_purposes:
            summary_text += "- Employee onboarding and checklists\n"
        summary_text += "- Data organization and collaboration\n"
        
        return {
            'spreadsheet_title': spreadsheet_title,
            'total_sheets': len(successful_sheets),
            'sales_sheets_count': len(sales_sheets),
            'most_used_sheets': most_used_sheets[:10],
            'most_common_purposes': most_common_purposes,
            'key_sheets': key_sheets[:10],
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
        
        # Get spreadsheet ID
        spreadsheet_id = input_data.get('spreadsheet_id') or input_data.get('spreadsheet_ids', [])
        
        if isinstance(spreadsheet_id, list):
            spreadsheet_id = spreadsheet_id[0] if spreadsheet_id else None
        
        if not spreadsheet_id:
            result = {
                'status': 'error',
                'error': 'spreadsheet_id required in input'
            }
            print(json.dumps(result))
            sys.exit(1)
        
        # Get credentials
        credentials_path = input_data.get('GOOGLE_CREDENTIALS_PATH') or os.getenv('GOOGLE_CREDENTIALS_PATH')
        token_path = input_data.get('GOOGLE_TOKEN_PATH') or os.getenv('GOOGLE_TOKEN_PATH')
        mcp_available = input_data.get('mcp_available', False)
        
        # Initialize analyzer
        analyzer = GoogleSheetsAnalyzer(
            credentials_path=credentials_path,
            token_path=token_path,
            mcp_available=mcp_available
        )
        
        # Analyze spreadsheet
        result = analyzer.analyze_spreadsheet(spreadsheet_id)
        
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
