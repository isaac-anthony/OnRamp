"""
Trello Analyzer - Layer 3 Execution Script
Analyzes Trello boards, retrieves lists and cards relevant to sales teams.
Summarizes how Trello is used and provides high-level overview.
"""

import os
import json
import sys
from typing import Dict, List, Optional, Any
from pathlib import Path
from collections import Counter
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import requests for API calls
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


class TrelloAnalyzer:
    """Analyze Trello boards, lists, and cards for sales relevance."""
    
    def __init__(self, api_key: Optional[str] = None, api_token: Optional[str] = None, mcp_available: bool = False):
        self.api_key = api_key or os.getenv('TRELLO_API_KEY')
        self.api_token = api_token or os.getenv('TRELLO_API_TOKEN')
        self.base_url = 'https://api.trello.com/1'
        self.tmp_dir = Path(__file__).parent.parent / ".tmp" / "trello"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self.mcp_available = mcp_available
        
        # Sales-related keywords for identifying sales boards/lists/cards
        self.sales_keywords = [
            'sales', 'revenue', 'deals', 'accounts', 'clients', 'customers',
            'pipeline', 'leads', 'prospects', 'opportunities', 'quotes',
            'invoices', 'contracts', 'demo', 'meeting', 'call', 'close',
            'territory', 'account manager', 'account executive', 'sdr', 'bdr',
            'crm', 'forecast', 'booking', 'renewal', 'proposal'
        ]
    
    def _make_api_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Make a request to Trello API."""
        if not self.api_key or not self.api_token:
            return {'error': 'API credentials not provided'}
        
        if not REQUESTS_AVAILABLE:
            return {'error': 'requests library not available'}
        
        url = f"{self.base_url}/{endpoint}"
        default_params = {
            'key': self.api_key,
            'token': self.api_token
        }
        
        if params:
            default_params.update(params)
        
        try:
            response = requests.get(url, params=default_params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': str(e)}
    
    def _fetch_via_mcp(self, resource_type: str, resource_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Fetch data via MCP if available."""
        if not self.mcp_available:
            return None
        
        # This would use MCP SDK in a real implementation
        # For now, return None to fall back to direct API
        # In production, this would call MCP server methods
        return None
    
    def get_board_info(self, board_id: str) -> Dict[str, Any]:
        """Get information about a board."""
        # Try MCP first if available
        if self.mcp_available:
            mcp_result = self._fetch_via_mcp('board', board_id)
            if mcp_result:
                return mcp_result
        
        # Fall back to direct API
        params = {
            'fields': 'name,desc,closed,url,dateLastActivity',
            'lists': 'open',
            'list_fields': 'name,pos,closed'
        }
        result = self._make_api_request(f'boards/{board_id}', params=params)
        
        if 'error' in result:
            return result
        
        # Store board info
        board_file = self.tmp_dir / f"board_{board_id}.json"
        with open(board_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        return result
    
    def get_board_lists(self, board_id: str) -> List[Dict[str, Any]]:
        """Get all lists in a board."""
        # Try MCP first if available
        if self.mcp_available:
            mcp_result = self._fetch_via_mcp('board_lists', board_id)
            if mcp_result:
                return mcp_result if isinstance(mcp_result, list) else []
        
        # Fall back to direct API
        params = {
            'fields': 'name,pos,closed',
            'cards': 'open',
            'card_fields': 'name,desc,idList,due,labels,members'
        }
        result = self._make_api_request(f'boards/{board_id}/lists', params=params)
        
        if 'error' in result:
            return []
        
        return result if isinstance(result, list) else []
    
    def get_list_cards(self, list_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get cards from a list."""
        params = {
            'fields': 'name,desc,idList,due,dateLastActivity,labels,members',
            'limit': limit
        }
        result = self._make_api_request(f'lists/{list_id}/cards', params=params)
        
        if 'error' in result:
            return []
        
        return result if isinstance(result, list) else []
    
    def is_sales_relevant(self, name: str, description: str = '') -> Dict[str, Any]:
        """Determine if a board/list/card is relevant to sales teams."""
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
    
    def analyze_list(self, list_data: Dict[str, Any], board_id: str) -> Dict[str, Any]:
        """Analyze a single list."""
        list_id = list_data.get('id', '')
        list_name = list_data.get('name', '')
        
        # Check sales relevance
        sales_relevance = self.is_sales_relevant(list_name)
        
        # Get cards in list
        cards = list_data.get('cards', [])
        if not cards:
            cards = self.get_list_cards(list_id)
        
        # Analyze cards
        sales_cards = []
        card_count = len(cards)
        
        for card in cards[:50]:  # Limit to first 50 cards
            card_name = card.get('name', '')
            card_desc = card.get('desc', '')
            
            # Check card sales relevance
            card_relevance = self.is_sales_relevant(card_name, card_desc)
            
            if card_relevance['relevance'] in ['high', 'medium']:
                sales_cards.append({
                    'name': card_name,
                    'relevance': card_relevance['relevance'],
                    'has_due_date': bool(card.get('due')),
                    'label_count': len(card.get('labels', [])),
                    'member_count': len(card.get('members', []))
                })
        
        # Determine list purpose based on name and cards
        purpose = self._infer_list_purpose(list_name, sales_cards)
        
        return {
            'id': list_id,
            'name': list_name,
            'card_count': card_count,
            'sales_relevance': sales_relevance,
            'sales_cards_count': len(sales_cards),
            'sales_cards': sales_cards[:10],  # Top 10 sales cards
            'purpose': purpose
        }
    
    def _infer_list_purpose(self, list_name: str, sales_cards: List[Dict[str, Any]]) -> str:
        """Infer the purpose of a list based on name and cards."""
        name_lower = list_name.lower()
        
        # Pipeline stages
        if any(word in name_lower for word in ['lead', 'prospect', 'qualify', 'discovery']):
            return 'Lead Qualification'
        elif any(word in name_lower for word in ['proposal', 'quote', 'negotiate']):
            return 'Proposal & Negotiation'
        elif any(word in name_lower for word in ['close', 'won', 'lost', 'deal']):
            return 'Deal Closure'
        elif any(word in name_lower for word in ['follow', 'nurture', 'nurturing']):
            return 'Lead Nurturing'
        elif any(word in name_lower for word in ['demo', 'presentation', 'meeting']):
            return 'Demos & Meetings'
        elif any(word in name_lower for word in ['todo', 'to do', 'backlog']):
            return 'Task Backlog'
        elif any(word in name_lower for word in ['progress', 'in progress', 'working']):
            return 'In Progress'
        elif any(word in name_lower for word in ['done', 'complete', 'finished']):
            return 'Completed'
        elif any(word in name_lower for word in ['blocked', 'stuck', 'waiting']):
            return 'Blocked/Waiting'
        else:
            return 'General'
    
    def analyze_board(self, board_id: str) -> Dict[str, Any]:
        """Analyze a single board."""
        # Get board info
        board_info = self.get_board_info(board_id)
        
        if 'error' in board_info:
            return {
                'status': 'error',
                'board_id': board_id,
                'error': board_info['error']
            }
        
        board_name = board_info.get('name', '')
        board_desc = board_info.get('desc', '')
        
        # Check board sales relevance
        board_relevance = self.is_sales_relevant(board_name, board_desc)
        
        # Get lists
        lists = self.get_board_lists(board_id)
        
        # Analyze lists
        analyzed_lists = []
        sales_lists = []
        total_cards = 0
        
        for list_data in lists:
            analyzed = self.analyze_list(list_data, board_id)
            analyzed_lists.append(analyzed)
            total_cards += analyzed['card_count']
            
            # Track sales-relevant lists
            if analyzed['sales_relevance']['relevance'] in ['high', 'medium']:
                sales_lists.append({
                    'name': analyzed['name'],
                    'purpose': analyzed['purpose'],
                    'relevance': analyzed['sales_relevance']['relevance'],
                    'card_count': analyzed['card_count'],
                    'sales_cards_count': analyzed['sales_cards_count']
                })
        
        # Determine board use case
        use_case = self._determine_board_use_case(board_name, board_desc, analyzed_lists)
        
        # Determine activity level
        if total_cards > 500:
            activity_level = 'very_high'
        elif total_cards > 200:
            activity_level = 'high'
        elif total_cards > 50:
            activity_level = 'medium'
        else:
            activity_level = 'low'
        
        return {
            'status': 'success',
            'board': {
                'id': board_id,
                'name': board_name,
                'description': board_desc,
                'url': board_info.get('url', ''),
                'last_activity': board_info.get('dateLastActivity', '')
            },
            'sales_relevance': board_relevance,
            'use_case': use_case,
            'list_count': len(lists),
            'total_cards': total_cards,
            'activity_level': activity_level,
            'sales_lists': sales_lists,
            'lists': analyzed_lists
        }
    
    def _determine_board_use_case(self, board_name: str, board_desc: str, lists: List[Dict[str, Any]]) -> str:
        """Determine the primary use case of a board."""
        text = (board_name + ' ' + board_desc).lower()
        list_purposes = [l.get('purpose', '') for l in lists]
        
        # Check for pipeline tracking
        if any('pipeline' in text or 'deal' in text or 'sales' in text for _ in [1]):
            return 'Sales Pipeline Tracking'
        
        # Check list purposes
        if any('Lead Qualification' in p or 'Proposal' in p or 'Deal Closure' in p for p in list_purposes):
            return 'Sales Pipeline Tracking'
        
        # Check for project management
        if any('backlog' in text or 'sprint' in text or 'project' in text for _ in [1]):
            return 'Project Management'
        
        # Check for task management
        if any('task' in text or 'todo' in text or 'kanban' in text for _ in [1]):
            return 'Task Management'
        
        # Check list purposes
        if any('Task Backlog' in p or 'In Progress' in p or 'Completed' in p for p in list_purposes):
            return 'Task Management'
        
        return 'General Workflow'
    
    def analyze_multiple_boards(self, board_ids: List[str]) -> Dict[str, Any]:
        """Analyze multiple boards and generate overview."""
        results = []
        sales_boards = []
        all_use_cases = []
        
        for board_id in board_ids:
            try:
                result = self.analyze_board(board_id)
                results.append(result)
                
                # Track sales-relevant boards
                if result.get('status') == 'success':
                    relevance = result.get('sales_relevance', {}).get('relevance', 'none')
                    if relevance in ['high', 'medium']:
                        sales_boards.append({
                            'board_id': board_id,
                            'name': result['board']['name'],
                            'use_case': result.get('use_case', ''),
                            'relevance': relevance,
                            'list_count': result.get('list_count', 0),
                            'total_cards': result.get('total_cards', 0),
                            'sales_lists': [l['name'] for l in result.get('sales_lists', [])]
                        })
                    
                    all_use_cases.append(result.get('use_case', 'Unknown'))
            
            except Exception as e:
                results.append({
                    'status': 'error',
                    'board_id': board_id,
                    'error': str(e)
                })
        
        # Generate overview
        overview = self._generate_overview(results, sales_boards, all_use_cases)
        
        # Store full analysis
        analysis_file = self.tmp_dir / "full_analysis.json"
        with open(analysis_file, 'w') as f:
            json.dump({
                'boards': results,
                'sales_boards': sales_boards,
                'overview': overview
            }, f, indent=2)
        
        return {
            'status': 'success',
            'boards_analyzed': len(results),
            'sales_boards': sales_boards,
            'all_boards': results,
            'overview': overview
        }
    
    def _generate_overview(self, all_results: List[Dict[str, Any]], sales_boards: List[Dict[str, Any]], 
                         use_cases: List[str]) -> Dict[str, Any]:
        """Generate high-level overview of Trello usage."""
        successful_boards = [r for r in all_results if r.get('status') == 'success']
        
        # Count use cases
        use_case_counts = Counter(use_cases)
        most_common_use_cases = [uc for uc, count in use_case_counts.most_common(10)]
        
        # Key boards (high activity or sales-relevant)
        key_boards = []
        for result in successful_boards:
            board = result.get('board', {})
            activity = result.get('activity_level', 'low')
            relevance = result.get('sales_relevance', {}).get('relevance', 'none')
            use_case = result.get('use_case', '')
            
            if activity in ['high', 'very_high'] or relevance in ['high', 'medium']:
                key_boards.append({
                    'name': board.get('name', ''),
                    'use_case': use_case,
                    'activity': activity,
                    'sales_relevance': relevance,
                    'list_count': result.get('list_count', 0),
                    'total_cards': result.get('total_cards', 0)
                })
        
        # Generate text summary
        summary_text = f"Trello Usage Overview\n\n"
        summary_text += f"Total Boards Analyzed: {len(successful_boards)}\n"
        summary_text += f"Sales-Relevant Boards: {len(sales_boards)}\n\n"
        
        if sales_boards:
            summary_text += "Key Sales Boards:\n"
            for board in sales_boards[:5]:
                summary_text += f"- {board['name']} ({board['use_case']}, {board['total_cards']} cards)\n"
            summary_text += "\n"
        
        if most_common_use_cases:
            summary_text += "Primary Use Cases:\n"
            for use_case in most_common_use_cases[:5]:
                count = use_case_counts[use_case]
                summary_text += f"- {use_case} ({count} board{'s' if count > 1 else ''})\n"
            summary_text += "\n"
        
        summary_text += "Trello is primarily used for:\n"
        if 'Sales Pipeline Tracking' in most_common_use_cases:
            summary_text += "- Tracking sales pipelines and deals through stages\n"
        if 'Project Management' in most_common_use_cases:
            summary_text += "- Managing projects and coordinating team work\n"
        if 'Task Management' in most_common_use_cases:
            summary_text += "- Organizing tasks and tracking completion\n"
        summary_text += "- Visual workflow management and collaboration\n"
        
        return {
            'total_boards': len(successful_boards),
            'sales_boards_count': len(sales_boards),
            'most_common_use_cases': most_common_use_cases,
            'key_boards': key_boards[:10],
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
        
        # Get board IDs
        board_ids = input_data.get('board_ids', [])
        if isinstance(board_ids, str):
            board_ids = [board_ids]  # Single board ID as string
        
        # Get API credentials
        api_key = input_data.get('TRELLO_API_KEY') or os.getenv('TRELLO_API_KEY')
        api_token = input_data.get('TRELLO_API_TOKEN') or os.getenv('TRELLO_API_TOKEN')
        mcp_available = input_data.get('mcp_available', False)
        
        # MCP can be used without API credentials
        if not mcp_available and (not api_key or not api_token):
            result = {
                'status': 'error',
                'error': 'TRELLO_API_KEY and TRELLO_API_TOKEN required in input or environment (or use MCP)'
            }
            print(json.dumps(result))
            sys.exit(1)
        
        # Initialize analyzer
        analyzer = TrelloAnalyzer(
            api_key=api_key,
            api_token=api_token,
            mcp_available=mcp_available
        )
        
        # Analyze boards
        if len(board_ids) == 1:
            # Single board analysis
            result = analyzer.analyze_board(board_ids[0])
        elif len(board_ids) > 1:
            # Multiple board analysis
            result = analyzer.analyze_multiple_boards(board_ids)
        else:
            result = {
                'status': 'error',
                'error': 'No board IDs provided'
            }
        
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
