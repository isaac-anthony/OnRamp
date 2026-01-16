"""
SmartSuite Analyzer - Layer 3 Execution Script
Analyzes SmartSuite workspace, gathers solutions, tables, and fields relevant to sales teams.
Summarizes usage patterns and provides high-level overview.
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


class SmartSuiteAnalyzer:
    """Analyze SmartSuite workspace structure and sales relevance."""
    
    def __init__(self, api_key: Optional[str] = None, api_token: Optional[str] = None, mcp_available: bool = False):
        self.api_key = api_key or os.getenv('SMARTSUITE_API_KEY')
        self.api_token = api_token or os.getenv('SMARTSUITE_API_TOKEN')
        self.base_url = 'https://app.smartsuite.com/api/v1'
        self.tmp_dir = Path(__file__).parent.parent / ".tmp" / "smartsuite"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self.mcp_available = mcp_available
        
        # Sales-related keywords for identifying sales solutions/tables
        self.sales_keywords = [
            'sales', 'revenue', 'deals', 'accounts', 'clients', 'customers',
            'pipeline', 'leads', 'prospects', 'opportunities', 'quotes',
            'invoices', 'contracts', 'demo', 'meeting', 'call', 'close',
            'territory', 'account manager', 'account executive', 'sdr', 'bdr',
            'crm', 'forecast', 'booking', 'renewal'
        ]
    
    def _fetch_via_mcp(self, resource_type: str, resource_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Fetch data via MCP if available."""
        if not self.mcp_available:
            return None
        
        # This would use MCP SDK in a real implementation
        # For now, return None to fall back to direct API
        # In production, this would call MCP server methods
        return None
    
    def _make_api_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None, method: str = 'GET') -> Dict[str, Any]:
        """Make a request to SmartSuite API."""
        if not self.api_key or not self.api_token:
            return {'error': 'API credentials not provided'}
        
        if not REQUESTS_AVAILABLE:
            return {'error': 'requests library not available'}
        
        url = f"{self.base_url}/{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.api_token}',
            'apikey': self.api_key,
            'Content-Type': 'application/json'
        }
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, headers=headers, json=params, timeout=30)
            else:
                return {'error': f'Unsupported method: {method}'}
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': str(e)}
    
    def get_workspace_info(self) -> Dict[str, Any]:
        """Get workspace information."""
        # Try MCP first if available
        if self.mcp_available:
            mcp_result = self._fetch_via_mcp('workspace')
            if mcp_result:
                return mcp_result
        
        # Fall back to direct API
        result = self._make_api_request('workspaces')
        
        if 'error' in result:
            return result
        
        # Store workspace info
        workspace_file = self.tmp_dir / "workspace_info.json"
        with open(workspace_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        return result
    
    def get_solutions(self) -> List[Dict[str, Any]]:
        """Get all solutions in the workspace."""
        result = self._make_api_request('solutions')
        
        if 'error' in result:
            return []
        
        solutions = result.get('data', []) if isinstance(result, dict) else result
        
        # Store solutions
        solutions_file = self.tmp_dir / "solutions.json"
        with open(solutions_file, 'w') as f:
            json.dump(solutions, f, indent=2)
        
        return solutions if isinstance(solutions, list) else []
    
    def get_solution_tables(self, solution_id: str) -> List[Dict[str, Any]]:
        """Get all tables in a solution."""
        result = self._make_api_request(f'solutions/{solution_id}/tables')
        
        if 'error' in result:
            return []
        
        tables = result.get('data', []) if isinstance(result, dict) else result
        
        return tables if isinstance(tables, list) else []
    
    def get_table_fields(self, table_id: str) -> List[Dict[str, Any]]:
        """Get all fields in a table."""
        result = self._make_api_request(f'tables/{table_id}/fields')
        
        if 'error' in result:
            return []
        
        fields = result.get('data', []) if isinstance(result, dict) else result
        
        return fields if isinstance(fields, list) else []
    
    def get_table_records(self, table_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get sample records from a table to understand usage."""
        params = {'limit': limit}
        result = self._make_api_request(f'tables/{table_id}/records', params=params)
        
        if 'error' in result:
            return []
        
        records = result.get('data', []) if isinstance(result, dict) else result
        
        return records if isinstance(records, list) else []
    
    def is_sales_relevant(self, name: str, description: str = '') -> Dict[str, Any]:
        """Determine if a solution/table is relevant to sales teams."""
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
    
    def analyze_solution(self, solution: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a single solution."""
        solution_id = solution.get('id', '')
        solution_name = solution.get('name', '')
        solution_description = solution.get('description', '')
        
        # Check sales relevance
        sales_relevance = self.is_sales_relevant(solution_name, solution_description)
        
        # Get tables in solution
        tables = self.get_solution_tables(solution_id)
        
        # Analyze tables
        analyzed_tables = []
        total_records = 0
        sales_tables = []
        
        for table in tables[:10]:  # Limit to first 10 tables per solution
            table_id = table.get('id', '')
            table_name = table.get('name', '')
            table_description = table.get('description', '')
            
            # Check table sales relevance
            table_relevance = self.is_sales_relevant(table_name, table_description)
            
            # Get fields
            fields = self.get_table_fields(table_id)
            
            # Get sample records to estimate usage
            records = self.get_table_records(table_id, limit=10)
            record_count = len(records)
            total_records += record_count
            
            # Identify key fields
            key_fields = []
            for field in fields[:20]:  # Limit to first 20 fields
                field_name = field.get('name', '')
                field_type = field.get('type', '')
                
                # Check if field is sales-relevant
                field_relevance = self.is_sales_relevant(field_name)
                if field_relevance['relevance'] in ['high', 'medium']:
                    key_fields.append({
                        'name': field_name,
                        'type': field_type,
                        'relevance': field_relevance['relevance']
                    })
            
            analyzed_table = {
                'id': table_id,
                'name': table_name,
                'description': table_description,
                'field_count': len(fields),
                'key_fields': key_fields[:10],  # Top 10 key fields
                'sales_relevance': table_relevance,
                'sample_record_count': record_count
            }
            
            analyzed_tables.append(analyzed_table)
            
            if table_relevance['relevance'] in ['high', 'medium']:
                sales_tables.append({
                    'name': table_name,
                    'relevance': table_relevance['relevance'],
                    'key_fields': [f['name'] for f in key_fields[:5]]
                })
        
        # Determine usage level
        if total_records > 1000:
            usage_level = 'very_high'
        elif total_records > 500:
            usage_level = 'high'
        elif total_records > 100:
            usage_level = 'medium'
        else:
            usage_level = 'low'
        
        return {
            'id': solution_id,
            'name': solution_name,
            'description': solution_description,
            'sales_relevance': sales_relevance,
            'table_count': len(tables),
            'analyzed_tables': len(analyzed_tables),
            'sales_tables': sales_tables,
            'tables': analyzed_tables,
            'usage_level': usage_level,
            'total_records': total_records
        }
    
    def analyze_workspace(self) -> Dict[str, Any]:
        """Analyze entire SmartSuite workspace."""
        # Get workspace info
        workspace_info = self.get_workspace_info()
        
        # Get all solutions
        solutions = self.get_solutions()
        
        if not solutions:
            return {
                'status': 'error',
                'error': 'No solutions found or API error',
                'workspace_info': workspace_info
            }
        
        # Analyze each solution
        analyzed_solutions = []
        sales_solutions = []
        all_tables = []
        all_key_fields = []
        
        for solution in solutions[:20]:  # Limit to first 20 solutions
            try:
                analyzed = self.analyze_solution(solution)
                analyzed_solutions.append(analyzed)
                
                # Track sales-relevant solutions
                if analyzed['sales_relevance']['relevance'] in ['high', 'medium']:
                    sales_solutions.append({
                        'name': analyzed['name'],
                        'relevance': analyzed['sales_relevance']['relevance'],
                        'table_count': analyzed['table_count'],
                        'sales_tables': [t['name'] for t in analyzed['sales_tables']]
                    })
                
                # Collect all tables and fields
                for table in analyzed['tables']:
                    all_tables.append({
                        'solution': analyzed['name'],
                        'table': table['name'],
                        'relevance': table['sales_relevance']['relevance'],
                        'field_count': table['field_count']
                    })
                    all_key_fields.extend([f['name'] for f in table['key_fields']])
            
            except Exception as e:
                # Continue with other solutions if one fails
                analyzed_solutions.append({
                    'id': solution.get('id', ''),
                    'name': solution.get('name', ''),
                    'error': str(e)
                })
        
        # Generate summary
        summary = self._generate_summary(
            workspace_info,
            analyzed_solutions,
            sales_solutions,
            all_tables,
            all_key_fields
        )
        
        # Store full analysis
        analysis_file = self.tmp_dir / "full_analysis.json"
        with open(analysis_file, 'w') as f:
            json.dump({
                'workspace_info': workspace_info,
                'solutions': analyzed_solutions,
                'sales_solutions': sales_solutions,
                'summary': summary
            }, f, indent=2)
        
        return {
            'status': 'success',
            'workspace_info': workspace_info,
            'total_solutions': len(solutions),
            'analyzed_solutions': len(analyzed_solutions),
            'sales_solutions': sales_solutions,
            'all_solutions': analyzed_solutions,
            'summary': summary
        }
    
    def _generate_summary(self, workspace_info: Dict[str, Any], solutions: List[Dict[str, Any]], 
                         sales_solutions: List[Dict[str, Any]], all_tables: List[Dict[str, Any]],
                         key_fields: List[str]) -> Dict[str, Any]:
        """Generate high-level summary for onboarding."""
        # Count most used solutions
        solution_usage = Counter()
        for sol in solutions:
            if 'usage_level' in sol:
                solution_usage[sol['name']] = sol.get('total_records', 0)
        
        most_used_solutions = [name for name, count in solution_usage.most_common(10)]
        
        # Count most used tables
        table_usage = Counter()
        for table in all_tables:
            table_usage[f"{table['solution']} - {table['table']}"] = table.get('field_count', 0)
        
        most_used_tables = [name for name, count in table_usage.most_common(10)]
        
        # Most common key fields
        field_counts = Counter(key_fields)
        most_common_fields = [field for field, count in field_counts.most_common(15)]
        
        # Sales-relevant tables
        sales_tables = [t for t in all_tables if t['relevance'] in ['high', 'medium']]
        
        # Generate text summary
        workspace_name = workspace_info.get('name', 'SmartSuite') if isinstance(workspace_info, dict) else 'SmartSuite'
        
        summary_text = f"SmartSuite Overview for {workspace_name}\n\n"
        summary_text += f"Total Solutions Analyzed: {len(solutions)}\n"
        summary_text += f"Sales-Relevant Solutions: {len(sales_solutions)}\n\n"
        
        if sales_solutions:
            summary_text += "Key Sales Solutions:\n"
            for sol in sales_solutions[:5]:
                summary_text += f"- {sol['name']} ({sol['relevance']} relevance, {sol['table_count']} tables)\n"
            summary_text += "\n"
        
        if most_used_solutions:
            summary_text += "Most Used Solutions:\n"
            for sol_name in most_used_solutions[:5]:
                summary_text += f"- {sol_name}\n"
            summary_text += "\n"
        
        if sales_tables:
            summary_text += f"Sales-Relevant Tables: {len(sales_tables)} tables across solutions\n"
            summary_text += "These tables track sales activities, customer data, pipeline, and deals.\n\n"
        
        if most_common_fields:
            summary_text += "Common Key Fields:\n"
            summary_text += ", ".join(most_common_fields[:10])
            summary_text += "\n\n"
        
        summary_text += "SmartSuite is used to manage:\n"
        summary_text += "- Sales pipeline and deal tracking\n"
        summary_text += "- Customer and account information\n"
        summary_text += "- Project and task management\n"
        summary_text += "- Data organization and reporting\n"
        
        return {
            'workspace_name': workspace_name,
            'total_solutions': len(solutions),
            'sales_solutions_count': len(sales_solutions),
            'most_used_solutions': most_used_solutions[:10],
            'most_used_tables': most_used_tables[:10],
            'sales_tables_count': len(sales_tables),
            'most_common_fields': most_common_fields[:15],
            'sales_solutions': sales_solutions[:10],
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
        
        # Get API credentials
        api_key = input_data.get('SMARTSUITE_API_KEY') or os.getenv('SMARTSUITE_API_KEY')
        api_token = input_data.get('SMARTSUITE_API_TOKEN') or os.getenv('SMARTSUITE_API_TOKEN')
        mcp_available = input_data.get('mcp_available', False)
        
        # MCP can be used without API credentials
        if not mcp_available and (not api_key or not api_token):
            result = {
                'status': 'error',
                'error': 'SMARTSUITE_API_KEY and SMARTSUITE_API_TOKEN required in input or environment (or use MCP)'
            }
            print(json.dumps(result))
            sys.exit(1)
        
        # Initialize analyzer
        analyzer = SmartSuiteAnalyzer(
            api_key=api_key,
            api_token=api_token,
            mcp_available=mcp_available
        )
        
        # Analyze workspace
        result = analyzer.analyze_workspace()
        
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
