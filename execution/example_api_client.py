"""
Example API Client - Layer 3 Execution Script
Template for creating execution scripts that work with the orchestration system.
"""

import os
import json
import sys
from typing import Dict, Any
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def main():
    """
    Main entry point for execution scripts.
    Reads inputs from stdin (JSON) and outputs results as JSON.
    """
    # Read inputs from stdin
    try:
        input_data = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    except json.JSONDecodeError:
        input_data = {}
    
    # Get tool name from inputs or environment
    tool = input_data.get('tool', os.getenv('TOOL', 'unknown'))
    
    # Get API credentials from inputs or environment
    api_key = input_data.get('API_KEY') or os.getenv('API_KEY')
    
    # Example: Process the request
    result = {
        'status': 'success',
        'tool': tool,
        'data': {
            'message': 'This is an example execution script',
            'api_key_provided': bool(api_key),
            'inputs_received': list(input_data.keys())
        }
    }
    
    # Output results as JSON
    print(json.dumps(result))
    
    return result


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        error_result = {
            'status': 'error',
            'error': str(e),
            'error_type': type(e).__name__
        }
        print(json.dumps(error_result))
        sys.exit(1)
