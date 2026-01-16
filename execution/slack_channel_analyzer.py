"""
Slack Channel Analyzer - Layer 3 Execution Script
Analyzes Slack channels, retrieves messages, summarizes themes, and identifies sales-relevant channels.
"""

import os
import json
import sys
import re
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime, timedelta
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


class SlackChannelAnalyzer:
    """Analyze Slack channels and messages."""
    
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token or os.getenv('SLACK_API_TOKEN')
        self.base_url = 'https://slack.com/api'
        self.tmp_dir = Path(__file__).parent.parent / ".tmp" / "slack"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        
        # Sales-related keywords for identifying sales channels
        self.sales_keywords = [
            'sales', 'revenue', 'deals', 'accounts', 'clients', 'customers',
            'pipeline', 'leads', 'prospects', 'opportunities', 'quotes',
            'invoices', 'contracts', 'demo', 'meeting', 'call', 'close',
            'territory', 'account manager', 'account executive', 'sdr', 'bdr'
        ]
    
    def _make_api_request(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make a request to Slack API."""
        if not self.api_token:
            return {'ok': False, 'error': 'No API token provided'}
        
        if not REQUESTS_AVAILABLE:
            return {'ok': False, 'error': 'requests library not available'}
        
        url = f"{self.base_url}/{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.api_token}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'ok': False, 'error': str(e)}
    
    def get_channel_info(self, channel_id: str) -> Dict[str, Any]:
        """Get information about a channel."""
        params = {'channel': channel_id}
        result = self._make_api_request('conversations.info', params)
        
        if result.get('ok'):
            return {
                'id': channel_id,
                'name': result['channel'].get('name', ''),
                'purpose': result['channel'].get('purpose', {}).get('value', ''),
                'topic': result['channel'].get('topic', {}).get('value', ''),
                'member_count': result['channel'].get('num_members', 0),
                'is_private': result['channel'].get('is_private', False),
                'is_archived': result['channel'].get('is_archived', False)
            }
        else:
            return {'id': channel_id, 'error': result.get('error', 'Unknown error')}
    
    def get_channel_messages(self, channel_id: str, days: int = 30, limit: int = 1000) -> List[Dict[str, Any]]:
        """Retrieve recent messages from a channel."""
        messages = []
        cursor = None
        oldest_timestamp = int((datetime.now() - timedelta(days=days)).timestamp())
        
        while len(messages) < limit:
            params = {
                'channel': channel_id,
                'oldest': str(oldest_timestamp),
                'limit': min(200, limit - len(messages))  # Slack API max is 200
            }
            
            if cursor:
                params['cursor'] = cursor
            
            result = self._make_api_request('conversations.history', params)
            
            if not result.get('ok'):
                break
            
            channel_messages = result.get('messages', [])
            if not channel_messages:
                break
            
            # Filter out bot messages and system messages
            filtered_messages = [
                msg for msg in channel_messages
                if not msg.get('subtype') or msg.get('subtype') in ['thread_broadcast']
            ]
            
            messages.extend(filtered_messages)
            
            # Check if there are more messages
            response_metadata = result.get('response_metadata', {})
            cursor = response_metadata.get('next_cursor')
            
            if not cursor:
                break
        
        # Store messages for reference
        messages_file = self.tmp_dir / f"messages_{channel_id}.json"
        with open(messages_file, 'w') as f:
            json.dump(messages[:limit], f, indent=2)
        
        return messages[:limit]
    
    def analyze_message_themes(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze messages to identify main themes."""
        if not messages:
            return {
                'themes': [],
                'message_count': 0,
                'common_topics': [],
                'activity_level': 'low'
            }
        
        # Extract text from messages
        all_text = []
        for msg in messages:
            text = msg.get('text', '')
            # Remove user mentions and links
            text = re.sub(r'<@[^>]+>', '', text)
            text = re.sub(r'<[^>]+>', '', text)
            all_text.append(text.lower())
        
        # Extract common words (excluding stop words)
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you',
            'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'
        }
        
        # Count word frequencies
        word_counts = Counter()
        for text in all_text:
            words = re.findall(r'\b[a-z]{3,}\b', text)
            word_counts.update([w for w in words if w not in stop_words])
        
        # Identify themes based on keywords and common words
        themes = []
        common_topics = [word for word, count in word_counts.most_common(20)]
        
        # Categorize themes based on keywords
        theme_keywords = {
            'Sales & Deals': ['deal', 'sales', 'revenue', 'close', 'pipeline', 'opportunity', 'prospect', 'lead'],
            'Customer Support': ['issue', 'problem', 'bug', 'support', 'help', 'customer', 'client'],
            'Product Updates': ['feature', 'release', 'update', 'product', 'development', 'roadmap'],
            'Team Coordination': ['meeting', 'sync', 'standup', 'review', 'planning', 'status'],
            'Questions & Discussions': ['question', 'discuss', 'thought', 'opinion', 'idea', 'suggest'],
            'Announcements': ['announce', 'news', 'update', 'important', 'reminder', 'notice']
        }
        
        theme_scores = {}
        for theme, keywords in theme_keywords.items():
            score = sum(word_counts.get(keyword, 0) for keyword in keywords)
            if score > 0:
                theme_scores[theme] = score
        
        # Sort themes by score
        sorted_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)
        themes = [theme for theme, score in sorted_themes[:5]]  # Top 5 themes
        
        # Determine activity level
        message_count = len(messages)
        if message_count > 500:
            activity_level = 'very_high'
        elif message_count > 200:
            activity_level = 'high'
        elif message_count > 50:
            activity_level = 'medium'
        else:
            activity_level = 'low'
        
        return {
            'themes': themes,
            'message_count': message_count,
            'common_topics': common_topics[:10],
            'activity_level': activity_level,
            'theme_scores': dict(sorted_themes)
        }
    
    def is_sales_relevant(self, channel_info: Dict[str, Any], themes: Dict[str, Any]) -> Dict[str, Any]:
        """Determine if a channel is relevant to sales teams."""
        relevance_score = 0
        indicators = []
        
        # Check channel name
        channel_name = channel_info.get('name', '').lower()
        for keyword in self.sales_keywords:
            if keyword in channel_name:
                relevance_score += 3
                indicators.append(f"Channel name contains '{keyword}'")
        
        # Check channel purpose/topic
        purpose = (channel_info.get('purpose', '') + ' ' + channel_info.get('topic', '')).lower()
        for keyword in self.sales_keywords:
            if keyword in purpose:
                relevance_score += 2
                indicators.append(f"Channel description contains '{keyword}'")
        
        # Check themes
        theme_scores = themes.get('theme_scores', {})
        if 'Sales & Deals' in theme_scores:
            relevance_score += theme_scores['Sales & Deals']
            indicators.append("Messages contain sales-related themes")
        
        # Check activity level
        if themes.get('activity_level') in ['high', 'very_high']:
            relevance_score += 1
            indicators.append("High activity level")
        
        # Determine relevance level
        if relevance_score >= 10:
            relevance = 'high'
        elif relevance_score >= 5:
            relevance = 'medium'
        elif relevance_score >= 2:
            relevance = 'low'
        else:
            relevance = 'none'
        
        return {
            'relevance': relevance,
            'score': relevance_score,
            'indicators': indicators
        }
    
    def analyze_channel(self, channel_id: str, days: int = 30) -> Dict[str, Any]:
        """Analyze a single channel."""
        # Get channel info
        channel_info = self.get_channel_info(channel_id)
        if 'error' in channel_info:
            return {
                'status': 'error',
                'channel_id': channel_id,
                'error': channel_info['error']
            }
        
        # Get messages
        messages = self.get_channel_messages(channel_id, days=days)
        
        # Analyze themes
        themes = self.analyze_message_themes(messages)
        
        # Check sales relevance
        sales_relevance = self.is_sales_relevant(channel_info, themes)
        
        return {
            'status': 'success',
            'channel': {
                'id': channel_id,
                'name': channel_info.get('name', ''),
                'purpose': channel_info.get('purpose', ''),
                'topic': channel_info.get('topic', ''),
                'member_count': channel_info.get('member_count', 0),
                'is_private': channel_info.get('is_private', False)
            },
            'analysis': {
                'themes': themes,
                'sales_relevance': sales_relevance
            },
            'message_count': len(messages)
        }
    
    def analyze_multiple_channels(self, channel_ids: List[str], days: int = 30) -> Dict[str, Any]:
        """Analyze multiple channels and identify sales-relevant ones."""
        results = []
        sales_channels = []
        
        for channel_id in channel_ids:
            try:
                result = self.analyze_channel(channel_id, days=days)
                results.append(result)
                
                # Check if sales-relevant
                if result.get('status') == 'success':
                    relevance = result['analysis']['sales_relevance']['relevance']
                    if relevance in ['high', 'medium']:
                        sales_channels.append({
                            'channel_id': channel_id,
                            'name': result['channel']['name'],
                            'relevance': relevance,
                            'score': result['analysis']['sales_relevance']['score'],
                            'themes': result['analysis']['themes']['themes'],
                            'purpose': result['channel'].get('purpose', '')
                        })
            except Exception as e:
                results.append({
                    'status': 'error',
                    'channel_id': channel_id,
                    'error': str(e)
                })
        
        # Sort sales channels by relevance score
        sales_channels.sort(key=lambda x: x['score'], reverse=True)
        
        # Generate high-level overview
        overview = self._generate_overview(results, sales_channels)
        
        return {
            'status': 'success',
            'channels_analyzed': len(results),
            'sales_channels': sales_channels,
            'all_channels': results,
            'overview': overview
        }
    
    def _generate_overview(self, all_results: List[Dict[str, Any]], sales_channels: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate high-level overview of Slack usage."""
        successful_channels = [r for r in all_results if r.get('status') == 'success']
        
        # Count channel types
        private_count = sum(1 for r in successful_channels if r.get('channel', {}).get('is_private', False))
        public_count = len(successful_channels) - private_count
        
        # Aggregate themes
        all_themes = Counter()
        for result in successful_channels:
            themes = result.get('analysis', {}).get('themes', {}).get('themes', [])
            all_themes.update(themes)
        
        # Key channels (high activity or sales-relevant)
        key_channels = []
        for result in successful_channels:
            channel = result.get('channel', {})
            analysis = result.get('analysis', {})
            activity = analysis.get('themes', {}).get('activity_level', 'low')
            relevance = analysis.get('sales_relevance', {}).get('relevance', 'none')
            
            if activity in ['high', 'very_high'] or relevance in ['high', 'medium']:
                key_channels.append({
                    'name': channel.get('name', ''),
                    'purpose': channel.get('purpose', ''),
                    'activity': activity,
                    'sales_relevance': relevance,
                    'primary_themes': analysis.get('themes', {}).get('themes', [])[:3]
                })
        
        return {
            'total_channels_analyzed': len(successful_channels),
            'public_channels': public_count,
            'private_channels': private_count,
            'sales_relevant_channels': len(sales_channels),
            'key_channels': key_channels,
            'common_themes': [theme for theme, count in all_themes.most_common(10)],
            'slack_usage_summary': self._generate_usage_summary(successful_channels, sales_channels)
        }
    
    def _generate_usage_summary(self, channels: List[Dict[str, Any]], sales_channels: List[Dict[str, Any]]) -> str:
        """Generate a text summary of how Slack is used."""
        if not channels:
            return "No channels analyzed."
        
        summary_parts = []
        
        # Overall usage
        summary_parts.append(f"Slack is used across {len(channels)} analyzed channels.")
        
        # Sales focus
        if sales_channels:
            summary_parts.append(
                f"{len(sales_channels)} channels are identified as sales-relevant, "
                f"indicating a strong focus on sales activities and customer engagement."
            )
        
        # Key channels
        high_activity = [c for c in channels if c.get('analysis', {}).get('themes', {}).get('activity_level') in ['high', 'very_high']]
        if high_activity:
            summary_parts.append(
                f"{len(high_activity)} channels show high activity levels, "
                f"suggesting active team collaboration and communication."
            )
        
        # Common purposes
        purposes = [c.get('channel', {}).get('purpose', '') for c in channels if c.get('channel', {}).get('purpose')]
        if purposes:
            summary_parts.append(
                "Channels serve various purposes including team coordination, "
                "sales activities, customer support, and product discussions."
            )
        
        return " ".join(summary_parts)


def main():
    """Main entry point for the script."""
    try:
        # Read inputs from stdin
        if not sys.stdin.isatty():
            input_data = json.load(sys.stdin)
        else:
            input_data = {}
        
        # Get channel IDs from input
        channel_ids = input_data.get('channel_ids', [])
        if isinstance(channel_ids, str):
            channel_ids = [channel_ids]  # Single channel ID as string
        
        # Get days parameter
        days = input_data.get('days', 30)
        
        # Get API token
        api_token = input_data.get('SLACK_API_TOKEN') or os.getenv('SLACK_API_TOKEN')
        
        if not api_token:
            result = {
                'status': 'error',
                'error': 'SLACK_API_TOKEN not provided in input or environment'
            }
            print(json.dumps(result))
            sys.exit(1)
        
        # Initialize analyzer
        analyzer = SlackChannelAnalyzer(api_token=api_token)
        
        # Analyze channels
        if len(channel_ids) == 1:
            # Single channel analysis
            result = analyzer.analyze_channel(channel_ids[0], days=days)
        elif len(channel_ids) > 1:
            # Multiple channel analysis
            result = analyzer.analyze_multiple_channels(channel_ids, days=days)
        else:
            result = {
                'status': 'error',
                'error': 'No channel IDs provided'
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
