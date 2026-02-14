"""Main entry point and CLI for the Weather Agent.

This module provides command-line interface for running the weather agent
in both interactive and single-query modes.
"""

import argparse
import logging
import os
import sys
from typing import Optional

from dotenv import load_dotenv

from .agent import create_weather_agent
from .exceptions import WeatherAgentError


# Configure logging
def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the application.
    
    Args:
        verbose: If True, set logging level to DEBUG, otherwise INFO
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def validate_environment() -> None:
    """Validate that all required environment variables are present.
    
    Raises:
        SystemExit: If required environment variables are missing
    """
    required_vars = ["WEATHER_API_KEY"]
    
    # Check for at least one LLM API key
    model = os.environ.get("AGENT_MODEL", "gpt-4o-mini")
    
    llm_key_found = False
    if model.startswith("gpt-") or model.startswith("o1-"):
        if os.environ.get("OPENAI_API_KEY"):
            llm_key_found = True
        else:
            required_vars.append("OPENAI_API_KEY")
    elif model.startswith("claude-"):
        if os.environ.get("ANTHROPIC_API_KEY"):
            llm_key_found = True
        else:
            required_vars.append("ANTHROPIC_API_KEY")
    else:
        # Unknown model, check for any LLM key
        if os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY"):
            llm_key_found = True
    
    # Validate required variables
    missing_vars = []
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Error: Missing required environment variables:", file=sys.stderr)
        for var in missing_vars:
            print(f"  - {var}", file=sys.stderr)
        print("\nPlease set these variables in your .env file or environment.", file=sys.stderr)
        print("See .env.example for guidance on obtaining API keys.", file=sys.stderr)
        sys.exit(1)


def interactive_mode(agent) -> None:
    """Run the agent in interactive conversation mode.
    
    Args:
        agent: Configured Strands agent instance
    """
    from .api_client import WeatherAPIClient
    from .persistent_tracker import PersistentUsageTracker
    
    # Initialize persistent tracker
    persistent_tracker = PersistentUsageTracker()
    
    print("🌤️  Weather Agent - Interactive Mode")
    print("=" * 50)
    print("Ask me about weather anywhere in the world!")
    print("Type 'quit', 'exit', or press Ctrl+C to exit.")
    print("=" * 50)
    print()
    
    total_input_tokens = 0
    total_output_tokens = 0
    total_tokens = 0
    query_count = 0
    
    try:
        while True:
            # Get user input
            try:
                user_input = input("You: ").strip()
            except EOFError:
                print("\nGoodbye! 👋")
                break
            
            # Check for exit commands
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye! 👋")
                break
            
            # Skip empty input
            if not user_input:
                continue
            
            query_count += 1
            
            try:
                # Call the agent directly
                response = agent(user_input)
                
                # Track token usage
                if hasattr(response, 'metrics'):
                    metrics = response.metrics.get_summary()
                    if 'accumulated_usage' in metrics:
                        usage = metrics['accumulated_usage']
                        total_input_tokens += usage.get('inputTokens', 0)
                        total_output_tokens += usage.get('outputTokens', 0)
                        total_tokens += usage.get('totalTokens', 0)
                
                # Extract and display the response text
                if hasattr(response, 'message') and response.message:
                    if hasattr(response.message, 'content'):
                        for content_block in response.message.content:
                            if hasattr(content_block, 'text'):
                                print(f"\n🤖 Agent: {content_block.text}\n")
                    else:
                        print(f"\n🤖 Agent: {response.message}\n")
                else:
                    print(f"\n🤖 Agent: {response}\n")
                
            except WeatherAgentError as e:
                print(f"\n❌ Error: {str(e)}\n", file=sys.stderr)
            except Exception as e:
                print(f"\n❌ Unexpected error: {str(e)}\n", file=sys.stderr)
                logging.exception("Unexpected error in interactive mode")
    
    except KeyboardInterrupt:
        print("\n\nGoodbye! 👋")
    
    finally:
        # Calculate final metrics
        weather_requests = WeatherAPIClient.get_request_count()
        estimated_cost = 0.0
        
        if total_tokens > 0:
            input_cost = (total_input_tokens / 1_000_000) * 0.150
            output_cost = (total_output_tokens / 1_000_000) * 0.600
            estimated_cost = input_cost + output_cost
        
        # Record this invocation in persistent storage
        if query_count > 0:
            persistent_tracker.record_invocation(
                queries=query_count,
                weather_requests=weather_requests,
                input_tokens=total_input_tokens,
                output_tokens=total_output_tokens,
                total_tokens=total_tokens,
                estimated_cost=estimated_cost,
                mode="interactive"
            )
        
        # Print session summary
        if query_count > 0:
            print("\n" + "="*60)
            print("📊 Session Summary")
            print("="*60)
            print(f"💬 Queries processed: {query_count}")
            print(f"🌤️  Weather API requests: {weather_requests}")
            
            # LLM usage
            if total_tokens > 0:
                print(f"🤖 LLM API usage:")
                print(f"   - Input tokens: {total_input_tokens:,}")
                print(f"   - Output tokens: {total_output_tokens:,}")
                print(f"   - Total tokens: {total_tokens:,}")
                print(f"   - Estimated cost: ${estimated_cost:.6f}")
            
            print("="*60)
            
            # Print all-time statistics
            persistent_tracker.print_summary()


def single_query_mode(agent, query: str) -> None:
    """Run the agent for a single query and exit.
    
    Args:
        agent: Configured Strands agent instance
        query: Weather query to process
    """
    from .api_client import WeatherAPIClient
    from .persistent_tracker import PersistentUsageTracker
    
    # Initialize persistent tracker
    persistent_tracker = PersistentUsageTracker()
    
    try:
        # Call the agent directly (not agent.run())
        response = agent(query)
        
        # The response is an AgentResult object, get the message content
        if hasattr(response, 'message') and response.message:
            if hasattr(response.message, 'content'):
                for content_block in response.message.content:
                    if hasattr(content_block, 'text'):
                        print(content_block.text)
            else:
                print(response.message)
        else:
            print(response)
        
        # Collect usage metrics
        weather_requests = WeatherAPIClient.get_request_count()
        input_tokens = 0
        output_tokens = 0
        total_tokens = 0
        estimated_cost = 0.0
        
        # OpenAI/LLM usage from response metrics
        if hasattr(response, 'metrics'):
            metrics = response.metrics.get_summary()
            if 'accumulated_usage' in metrics:
                usage = metrics['accumulated_usage']
                input_tokens = usage.get('inputTokens', 0)
                output_tokens = usage.get('outputTokens', 0)
                total_tokens = usage.get('totalTokens', 0)
                
                # Calculate cost for gpt-4o-mini
                input_cost = (input_tokens / 1_000_000) * 0.150
                output_cost = (output_tokens / 1_000_000) * 0.600
                estimated_cost = input_cost + output_cost
        
        # Record this invocation in persistent storage
        persistent_tracker.record_invocation(
            queries=1,
            weather_requests=weather_requests,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost=estimated_cost,
            mode="single"
        )
        
        # Print current query summary
        print("\n" + "="*60)
        print("📊 API Usage Summary")
        print("="*60)
        
        # Weather API usage
        print(f"🌤️  Weather API requests: {weather_requests}")
        
        # LLM usage
        if total_tokens > 0:
            print(f"🤖 LLM API usage:")
            print(f"   - Input tokens: {input_tokens:,}")
            print(f"   - Output tokens: {output_tokens:,}")
            print(f"   - Total tokens: {total_tokens:,}")
            print(f"   - Estimated cost: ${estimated_cost:.6f}")
        
        if hasattr(response, 'metrics'):
            metrics = response.metrics.get_summary()
            if 'accumulated_metrics' in metrics:
                latency = metrics['accumulated_metrics'].get('latencyMs', 0)
                print(f"⏱️  Total latency: {latency:,}ms ({latency/1000:.2f}s)")
        
        print("="*60)
        
        # Print all-time statistics
        persistent_tracker.print_summary()
        
    except WeatherAgentError as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {str(e)}", file=sys.stderr)
        logging.exception("Unexpected error in single query mode")
        sys.exit(1)


def main() -> None:
    """Main entry point for the Weather Agent CLI."""
    parser = argparse.ArgumentParser(
        description="Weather Agent - Get weather information using natural language",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python -m weather_agent.main
  
  # Single query mode
  python -m weather_agent.main -q "What's the weather in London?"
  
  # With custom model
  python -m weather_agent.main --model gpt-4o
  
  # Verbose logging
  python -m weather_agent.main -v
        """
    )
    
    parser.add_argument(
        "-q", "--query",
        type=str,
        help="Single weather query to process (exits after response)"
    )
    
    parser.add_argument(
        "-m", "--model",
        type=str,
        help="LLM model to use (overrides AGENT_MODEL env var)"
    )
    
    parser.add_argument(
        "-t", "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature for response generation (default: 0.7)"
    )
    
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=500,
        help="Maximum tokens in response (default: 500)"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--no-env-file",
        action="store_true",
        help="Don't load .env file (use existing environment variables)"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(verbose=args.verbose)
    
    # Load environment variables from .env file
    if not args.no_env_file:
        load_dotenv()
        logging.info("Loaded environment variables from .env file")
    
    # Validate environment
    try:
        validate_environment()
    except SystemExit:
        raise
    
    # Create agent
    try:
        agent = create_weather_agent(
            model=args.model,
            temperature=args.temperature,
            max_tokens=args.max_tokens
        )
    except ValueError as e:
        print(f"❌ Configuration Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Failed to create agent: {str(e)}", file=sys.stderr)
        logging.exception("Failed to create agent")
        sys.exit(1)
    
    # Run in appropriate mode
    if args.query:
        single_query_mode(agent, args.query)
    else:
        interactive_mode(agent)


if __name__ == "__main__":
    main()
