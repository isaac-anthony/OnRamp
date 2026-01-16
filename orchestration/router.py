"""
Orchestration Router - Layer 2
Intelligent routing between directives and execution scripts.
Handles reading directives, gathering inputs, executing steps, error handling, and self-annealing.
"""

import os
import json
import re
import subprocess
import time
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('.tmp/orchestration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Tool to directive mapping
TOOL_DIRECTIVE_MAP = {
    'slack': 'onboard_slack',
    'gmail': 'onboard_gmail',
    'google_sheets': 'onboard_google_sheets',
    'google_calendar': 'onboard_google_calendar',
    'smartsuite': 'onboard_smartsuite',
    'trello': 'onboard_trello',
}


class DirectiveParser:
    """Parse markdown directives into structured format."""
    
    @staticmethod
    def parse_directive(content: str) -> Dict[str, Any]:
        """Parse a markdown directive into structured components."""
        parsed = {
            'goal': '',
            'inputs': [],
            'tools': [],
            'process_steps': [],
            'outputs': {},
            'edge_cases': [],
            'notes': {}
        }
        
        # Extract goal
        goal_match = re.search(r'## Goal\s*\n(.*?)(?=\n##|\Z)', content, re.DOTALL)
        if goal_match:
            parsed['goal'] = goal_match.group(1).strip()
        
        # Extract inputs
        inputs_match = re.search(r'## Inputs\s*\n(.*?)(?=\n##|\Z)', content, re.DOTALL)
        if inputs_match:
            inputs_text = inputs_match.group(1)
            parsed['inputs'] = [line.strip('- ').strip() for line in inputs_text.split('\n') if line.strip().startswith('-')]
        
        # Extract tools/scripts
        tools_match = re.search(r'## Tools/Scripts to Use\s*\n(.*?)(?=\n##|\Z)', content, re.DOTALL)
        if tools_match:
            tools_text = tools_match.group(1)
            parsed['tools'] = [line.strip('- ').strip() for line in tools_text.split('\n') if line.strip().startswith('-')]
        
        # Extract process steps
        process_match = re.search(r'## Process\s*\n(.*?)(?=\n## Outputs|\n## Edge Cases|\Z)', content, re.DOTALL)
        if process_match:
            process_text = process_match.group(1)
            # Extract step headers
            steps = re.findall(r'### Step \d+:(.*?)(?=### Step \d+:|##|\Z)', process_text, re.DOTALL)
            parsed['process_steps'] = [step.strip() for step in steps]
        
        # Extract outputs
        outputs_match = re.search(r'## Outputs\s*\n(.*?)(?=\n## Edge Cases|\n## Success Criteria|\Z)', content, re.DOTALL)
        if outputs_match:
            outputs_text = outputs_match.group(1)
            # Extract primary deliverable
            primary_match = re.search(r'### Primary Deliverable\s*\n(.*?)(?=\n###|\Z)', outputs_text, re.DOTALL)
            if primary_match:
                parsed['outputs']['primary'] = primary_match.group(1).strip()
            
            # Extract intermediate files
            intermediate_match = re.search(r'### Intermediate Files.*?\n(.*?)(?=\n###|\Z)', outputs_text, re.DOTALL)
            if intermediate_match:
                parsed['outputs']['intermediate'] = intermediate_match.group(1).strip()
        
        # Extract edge cases
        edge_cases_match = re.search(r'## Edge Cases\s*\n(.*?)(?=\n## Success Criteria|\n## Notes|\Z)', content, re.DOTALL)
        if edge_cases_match:
            edge_cases_text = edge_cases_match.group(1)
            parsed['edge_cases'] = [line.strip('- ').strip() for line in edge_cases_text.split('\n') if line.strip().startswith('-')]
        
        # Extract self-annealing notes
        self_annealing_match = re.search(r'## Self-Annealing Notes\s*\n(.*?)(?=\Z)', content, re.DOTALL)
        if self_annealing_match:
            notes_text = self_annealing_match.group(1)
            parsed['notes']['self_annealing'] = [line.strip('- ').strip() for line in notes_text.split('\n') if line.strip().startswith('-')]
        
        return parsed


class MCPClient:
    """Handle MCP server interactions."""
    
    @staticmethod
    def list_mcp_resources(server: Optional[str] = None) -> List[Dict[str, Any]]:
        """List available MCP resources."""
        try:
            # This would use the MCP SDK in a real implementation
            # For now, return empty list as placeholder
            logger.info(f"Listing MCP resources for server: {server}")
            return []
        except Exception as e:
            logger.error(f"Error listing MCP resources: {e}")
            return []
    
    @staticmethod
    def fetch_mcp_resource(server: str, uri: str) -> Optional[Dict[str, Any]]:
        """Fetch a resource from an MCP server."""
        try:
            # This would use the MCP SDK in a real implementation
            logger.info(f"Fetching MCP resource from {server}: {uri}")
            return None
        except Exception as e:
            logger.error(f"Error fetching MCP resource: {e}")
            return None
    
    @staticmethod
    def check_mcp_server_available(server_name: str) -> bool:
        """Check if an MCP server is available."""
        # Check for common MCP server names
        mcp_servers = ['trello', 'smartsuite', 'google_sheets', 'google_calendar', 'gmail', 'slack']
        return server_name.lower() in mcp_servers


class ExecutionEngine:
    """Execute Python scripts with error handling and retries."""
    
    def __init__(self, max_retries: int = 3, retry_delay: float = 1.0):
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.execution_dir = Path(__file__).parent.parent / "execution"
    
    def execute_script(self, script_name: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a Python script with given inputs."""
        script_path = self.execution_dir / f"{script_name}.py"
        
        if not script_path.exists():
            error_msg = f"Script not found: {script_name}"
            logger.error(error_msg)
            return {
                'status': 'error',
                'error': error_msg,
                'script': script_name
            }
        
        # Prepare environment
        env = os.environ.copy()
        env.update(inputs)
        
        # Try executing with retries
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"Executing {script_name} (attempt {attempt}/{self.max_retries})")
                
                result = subprocess.run(
                    ['python3', str(script_path)],
                    input=json.dumps(inputs),
                    text=True,
                    capture_output=True,
                    env=env,
                    timeout=300  # 5 minute timeout
                )
                
                if result.returncode == 0:
                    try:
                        output = json.loads(result.stdout) if result.stdout else {}
                        logger.info(f"Script {script_name} executed successfully")
                        return {
                            'status': 'success',
                            'output': output,
                            'script': script_name,
                            'attempt': attempt
                        }
                    except json.JSONDecodeError:
                        return {
                            'status': 'success',
                            'output': {'raw_output': result.stdout},
                            'script': script_name,
                            'attempt': attempt
                        }
                else:
                    error_msg = result.stderr or result.stdout or "Unknown error"
                    logger.warning(f"Script {script_name} failed (attempt {attempt}): {error_msg}")
                    
                    if attempt < self.max_retries:
                        time.sleep(self.retry_delay * attempt)  # Exponential backoff
                        continue
                    else:
                        return {
                            'status': 'error',
                            'error': error_msg,
                            'script': script_name,
                            'attempts': attempt
                        }
            
            except subprocess.TimeoutExpired:
                error_msg = f"Script {script_name} timed out after 5 minutes"
                logger.error(error_msg)
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay * attempt)
                    continue
                else:
                    return {
                        'status': 'error',
                        'error': error_msg,
                        'script': script_name,
                        'attempts': attempt
                    }
            
            except Exception as e:
                error_msg = f"Error executing {script_name}: {str(e)}"
                logger.error(error_msg, exc_info=True)
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay * attempt)
                    continue
                else:
                    return {
                        'status': 'error',
                        'error': error_msg,
                        'script': script_name,
                        'attempts': attempt
                    }
        
        return {
            'status': 'error',
            'error': 'Max retries exceeded',
            'script': script_name
        }


class Orchestrator:
    """Main orchestration class that coordinates the entire onboarding process."""
    
    def __init__(self):
        self.parser = DirectiveParser()
        self.mcp_client = MCPClient()
        self.execution_engine = ExecutionEngine()
        self.directives_dir = Path(__file__).parent.parent / "directives"
        self.tmp_dir = Path(__file__).parent.parent / ".tmp"
        self.tmp_dir.mkdir(exist_ok=True)
        self.learnings_log = self.tmp_dir / "learnings.json"
    
    def get_directive_for_tool(self, tool: str) -> Optional[str]:
        """Get the directive name for a given tool."""
        return TOOL_DIRECTIVE_MAP.get(tool.lower())
    
    def read_directive(self, directive_name: str) -> Optional[Dict[str, Any]]:
        """Read and parse a directive."""
        if not directive_name.endswith('.md'):
            directive_name += '.md'
        
        directive_path = self.directives_dir / directive_name
        
        if not directive_path.exists():
            logger.error(f"Directive not found: {directive_name}")
            return None
        
        with open(directive_path, 'r') as f:
            content = f.read()
        
        parsed = self.parser.parse_directive(content)
        parsed['name'] = directive_name
        parsed['path'] = str(directive_path)
        parsed['raw_content'] = content
        
        logger.info(f"Read directive: {directive_name}")
        return parsed
    
    def gather_inputs(self, directive: Dict[str, Any], tool: str, user_inputs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Gather inputs from MCP/API, environment, and user."""
        inputs = {}
        user_inputs = user_inputs or {}
        
        # Extract required inputs from directive
        required_inputs = directive.get('inputs', [])
        
        # Check for MCP server availability
        mcp_available = self.mcp_client.check_mcp_server_available(tool)
        
        # Gather from environment variables
        env_vars = {
            'SLACK_API_TOKEN': os.getenv('SLACK_API_TOKEN'),
            'GMAIL_API_KEY': os.getenv('GMAIL_API_KEY'),
            'GOOGLE_SHEETS_API_KEY': os.getenv('GOOGLE_SHEETS_API_KEY'),
            'GOOGLE_CALENDAR_API_KEY': os.getenv('GOOGLE_CALENDAR_API_KEY'),
            'TRELLO_API_KEY': os.getenv('TRELLO_API_KEY'),
            'TRELLO_API_TOKEN': os.getenv('TRELLO_API_TOKEN'),
            'SMARTSUITE_API_KEY': os.getenv('SMARTSUITE_API_KEY'),
        }
        
        inputs.update({k: v for k, v in env_vars.items() if v})
        inputs.update(user_inputs)
        inputs['mcp_available'] = mcp_available
        inputs['tool'] = tool
        
        logger.info(f"Gathered inputs for {tool}: {list(inputs.keys())}")
        return inputs
    
    def order_execution_steps(self, directive: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Order execution steps based on directive process."""
        steps = []
        process_steps = directive.get('process_steps', [])
        
        for i, step_content in enumerate(process_steps, 1):
            # Extract step information
            step_info = {
                'step_number': i,
                'content': step_content,
                'scripts': [],
                'mcp_operations': []
            }
            
            # Identify scripts mentioned in step
            tools = directive.get('tools', [])
            for tool in tools:
                if 'execution/' in tool:
                    script_name = tool.split('execution/')[-1].replace('.py', '')
                    step_info['scripts'].append(script_name)
            
            # Identify MCP operations
            if 'MCP' in step_content or 'mcp' in step_content.lower():
                step_info['mcp_operations'] = ['fetch_data', 'list_resources']
            
            steps.append(step_info)
        
        logger.info(f"Ordered {len(steps)} execution steps")
        return steps
    
    def execute_step(self, step: Dict[str, Any], inputs: Dict[str, Any], directive: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single step."""
        step_num = step['step_number']
        logger.info(f"Executing step {step_num}")
        
        results = {
            'step_number': step_num,
            'status': 'pending',
            'results': {},
            'errors': []
        }
        
        # Execute MCP operations if available
        if step.get('mcp_operations') and inputs.get('mcp_available'):
            for operation in step['mcp_operations']:
                try:
                    if operation == 'list_resources':
                        resources = self.mcp_client.list_mcp_resources(inputs.get('tool'))
                        results['results']['mcp_resources'] = resources
                    elif operation == 'fetch_data':
                        # This would be more specific based on the tool
                        logger.info(f"MCP fetch_data operation for step {step_num}")
                except Exception as e:
                    error_info = {
                        'operation': operation,
                        'error': str(e),
                        'timestamp': datetime.now().isoformat()
                    }
                    results['errors'].append(error_info)
                    logger.error(f"Error in MCP operation {operation}: {e}")
        
        # Execute scripts
        for script_name in step.get('scripts', []):
            script_result = self.execution_engine.execute_script(script_name, inputs)
            
            if script_result['status'] == 'success':
                results['results'][script_name] = script_result.get('output', {})
            else:
                error_info = {
                    'script': script_name,
                    'error': script_result.get('error', 'Unknown error'),
                    'timestamp': datetime.now().isoformat()
                }
                results['errors'].append(error_info)
                logger.error(f"Error executing {script_name}: {script_result.get('error')}")
        
        # Determine step status
        if results['errors']:
            results['status'] = 'partial' if results['results'] else 'error'
        else:
            results['status'] = 'success'
        
        return results
    
    def log_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """Log errors with context."""
        error_log = {
            'timestamp': datetime.now().isoformat(),
            'error': str(error),
            'error_type': type(error).__name__,
            'context': context
        }
        
        error_log_path = self.tmp_dir / "errors.json"
        
        # Load existing errors
        if error_log_path.exists():
            with open(error_log_path, 'r') as f:
                errors = json.load(f)
        else:
            errors = []
        
        errors.append(error_log)
        
        # Keep only last 100 errors
        errors = errors[-100:]
        
        with open(error_log_path, 'w') as f:
            json.dump(errors, f, indent=2)
        
        logger.error(f"Logged error: {error}", exc_info=True)
    
    def update_directive_with_learnings(self, directive_name: str, learnings: List[str]) -> bool:
        """Update directive with new learnings."""
        directive_path = self.directives_dir / directive_name
        
        if not directive_path.exists():
            logger.warning(f"Directive not found for updating: {directive_name}")
            return False
        
        # Load existing learnings
        if self.learnings_log.exists():
            with open(self.learnings_log, 'r') as f:
                all_learnings = json.load(f)
        else:
            all_learnings = {}
        
        # Add new learnings
        if directive_name not in all_learnings:
            all_learnings[directive_name] = []
        
        for learning in learnings:
            if learning not in all_learnings[directive_name]:
                all_learnings[directive_name].append({
                    'learning': learning,
                    'timestamp': datetime.now().isoformat()
                })
        
        # Save learnings
        with open(self.learnings_log, 'w') as f:
            json.dump(all_learnings, f, indent=2)
        
        # Update directive file with learnings in Self-Annealing Notes section
        with open(directive_path, 'r') as f:
            content = f.read()
        
        # Check if Self-Annealing Notes section exists
        if '## Self-Annealing Notes' not in content:
            # Add section before the end
            content += '\n\n## Self-Annealing Notes\n\n'
        
        # Add new learnings to the section
        learning_text = '\n'.join([f"- {l['learning']}" for l in all_learnings[directive_name][-10:]])  # Last 10 learnings
        content = re.sub(
            r'(## Self-Annealing Notes\s*\n)(.*?)(?=\n##|\Z)',
            r'\1' + learning_text + '\n',
            content,
            flags=re.DOTALL
        )
        
        with open(directive_path, 'w') as f:
            f.write(content)
        
        logger.info(f"Updated directive {directive_name} with {len(learnings)} new learnings")
        return True
    
    def create_final_output(self, directive: Dict[str, Any], execution_results: List[Dict[str, Any]], tool: str) -> Dict[str, Any]:
        """Create the final output deliverable."""
        # This would integrate with Google Sheets/Docs API to create the actual deliverable
        # For now, create a summary document
        
        output_dir = self.tmp_dir / tool
        output_dir.mkdir(exist_ok=True)
        
        output_summary = {
            'tool': tool,
            'directive': directive['name'],
            'timestamp': datetime.now().isoformat(),
            'steps_completed': len([r for r in execution_results if r['status'] in ['success', 'partial']]),
            'steps_failed': len([r for r in execution_results if r['status'] == 'error']),
            'results': execution_results,
            'output_path': str(output_dir / "onboarding_guide.md")
        }
        
        # Create markdown summary
        markdown_content = f"# {tool.upper()} Onboarding Guide\n\n"
        markdown_content += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        markdown_content += f"## Goal\n\n{directive.get('goal', '')}\n\n"
        markdown_content += "## Execution Summary\n\n"
        
        for result in execution_results:
            status_icon = "✅" if result['status'] == 'success' else "⚠️" if result['status'] == 'partial' else "❌"
            markdown_content += f"### Step {result['step_number']} {status_icon}\n\n"
            markdown_content += f"Status: {result['status']}\n\n"
            
            if result.get('results'):
                markdown_content += "Results:\n"
                for key, value in result['results'].items():
                    markdown_content += f"- {key}: {str(value)[:100]}...\n"
                markdown_content += "\n"
            
            if result.get('errors'):
                markdown_content += "Errors:\n"
                for error in result['errors']:
                    markdown_content += f"- {error.get('error', 'Unknown error')}\n"
                markdown_content += "\n"
        
        # Save markdown file
        with open(output_dir / "onboarding_guide.md", 'w') as f:
            f.write(markdown_content)
        
        # Save JSON summary
        with open(output_dir / "summary.json", 'w') as f:
            json.dump(output_summary, f, indent=2)
        
        logger.info(f"Created final output for {tool}")
        return output_summary
    
    def orchestrate(self, tool: str, user_inputs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Main orchestration method that coordinates the entire process."""
        logger.info(f"Starting orchestration for tool: {tool}")
        
        # Get directive name
        directive_name = self.get_directive_for_tool(tool)
        if not directive_name:
            error_msg = f"No directive found for tool: {tool}"
            logger.error(error_msg)
            return {
                'status': 'error',
                'error': error_msg,
                'tool': tool
            }
        
        # Read directive
        directive = self.read_directive(directive_name)
        if not directive:
            error_msg = f"Failed to read directive: {directive_name}"
            logger.error(error_msg)
            return {
                'status': 'error',
                'error': error_msg,
                'tool': tool
            }
        
        # Gather inputs
        inputs = self.gather_inputs(directive, tool, user_inputs)
        
        # Order execution steps
        steps = self.order_execution_steps(directive)
        
        # Execute steps
        execution_results = []
        learnings = []
        
        for step in steps:
            try:
                result = self.execute_step(step, inputs, directive)
                execution_results.append(result)
                
                # Collect learnings from errors
                if result.get('errors'):
                    for error in result['errors']:
                        learning = f"Step {step['step_number']} error: {error.get('error', 'Unknown')}"
                        learnings.append(learning)
                
            except Exception as e:
                self.log_error(e, {'step': step, 'tool': tool, 'directive': directive_name})
                execution_results.append({
                    'step_number': step['step_number'],
                    'status': 'error',
                    'error': str(e)
                })
                learnings.append(f"Step {step['step_number']} exception: {str(e)}")
        
        # Update directive with learnings
        if learnings:
            self.update_directive_with_learnings(f"{directive_name}.md", learnings)
        
        # Create final output
        final_output = self.create_final_output(directive, execution_results, tool)
        
        # Determine overall status
        all_success = all(r['status'] == 'success' for r in execution_results)
        any_success = any(r['status'] in ['success', 'partial'] for r in execution_results)
        
        if all_success:
            status = 'success'
        elif any_success:
            status = 'partial'
        else:
            status = 'error'
        
        return {
            'status': status,
            'tool': tool,
            'directive': directive_name,
            'steps_executed': len(execution_results),
            'final_output': final_output,
            'execution_results': execution_results
        }


def main():
    """Main entry point for the orchestration router."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python router.py <tool> [input_json]")
        print(f"Available tools: {', '.join(TOOL_DIRECTIVE_MAP.keys())}")
        sys.exit(1)
    
    tool = sys.argv[1]
    user_inputs = {}
    
    if len(sys.argv) > 2:
        try:
            user_inputs = json.loads(sys.argv[2])
        except json.JSONDecodeError:
            print(f"Invalid JSON input: {sys.argv[2]}")
            sys.exit(1)
    
    orchestrator = Orchestrator()
    result = orchestrator.orchestrate(tool, user_inputs)
    
    print(json.dumps(result, indent=2))
    
    if result['status'] == 'success':
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
