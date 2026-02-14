"""Strands agent configuration and initialization for the Weather Agent.

This module provides the configuration and initialization functions for creating
a Strands SDK agent that can answer weather-related queries using natural language.
"""

import logging
import os
from typing import Optional, Dict, Any

from strands import Agent
from strands.models import OpenAIModel

from .tools import get_current_weather, get_weather_forecast

# Configure logging
logger = logging.getLogger(__name__)


# System prompt for the weather assistant
WEATHER_AGENT_SYSTEM_PROMPT = """You are a helpful weather assistant. You can provide current weather conditions and forecasts for any location worldwide.

When users ask about weather, use the available tools to retrieve accurate data. Always specify the location and time period clearly.

Guidelines:
- For current weather queries, use the get_current_weather tool
- For forecast queries, use the get_weather_forecast tool
- If a location is ambiguous, ask for clarification
- Format responses in a friendly, conversational manner
- Include relevant details like temperature, conditions, humidity, and wind
- Use appropriate emoji or symbols to enhance readability when helpful
- If an error occurs, explain it clearly and suggest what the user can do

Remember:
- Temperature can be provided in Celsius (metric) or Fahrenheit (imperial)
- Forecasts are available for up to 7 days
- Always include units when mentioning measurements (°C, °F, mph, km/h, etc.)
"""


def get_agent_config(
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 500
) -> Dict[str, Any]:
    """Get the agent configuration dictionary.
    
    Args:
        model: LLM model to use. If None, uses AGENT_MODEL env var or defaults to "gpt-4o-mini"
        temperature: Sampling temperature for response generation (0.0-1.0)
        max_tokens: Maximum tokens in the response
        
    Returns:
        Dictionary with agent configuration
    """
    # Determine model to use
    if model is None:
        model = os.environ.get("AGENT_MODEL", "gpt-4o-mini")
    
    config = {
        "name": "Weather Agent",
        "description": "An AI agent that provides weather information for any location",
        "model": model,
        "system_prompt": WEATHER_AGENT_SYSTEM_PROMPT,
        "tools": [
            get_current_weather,
            get_weather_forecast
        ],
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    
    logger.info(f"Agent configuration created with model: {model}")
    return config


def create_weather_agent(
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 500
) -> Agent:
    """Create and return a configured Strands weather agent.
    
    This function initializes a Strands agent with the weather assistant configuration,
    validates required environment variables, and registers the weather tools.
    
    Args:
        model: LLM model to use. If None, uses AGENT_MODEL env var or defaults to "gpt-4o-mini"
        temperature: Sampling temperature for response generation (0.0-1.0)
        max_tokens: Maximum tokens in the response
        
    Returns:
        Configured Strands Agent instance ready to handle weather queries
        
    Raises:
        ValueError: If required environment variables are missing
        
    Example:
        >>> agent = create_weather_agent()
        >>> response = agent.run("What's the weather in London?")
    """
    # Validate required environment variables
    required_env_vars = ["WEATHER_API_KEY"]
    
    # Determine which LLM API key is needed based on model
    if model is None:
        model = os.environ.get("AGENT_MODEL", "gpt-4o-mini")
    
    # Check for appropriate LLM API key
    if model.startswith("gpt-") or model.startswith("o1-"):
        required_env_vars.append("OPENAI_API_KEY")
    elif model.startswith("claude-"):
        required_env_vars.append("ANTHROPIC_API_KEY")
    
    # Validate all required environment variables
    missing_vars = []
    for var in required_env_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        error_msg = f"Missing required environment variables: {', '.join(missing_vars)}"
        logger.error(error_msg)
        raise ValueError(
            f"{error_msg}\n\n"
            "Please set these variables in your .env file or environment.\n"
            "See .env.example for guidance on obtaining API keys."
        )
    
    # Get agent configuration
    config = get_agent_config(model=model, temperature=temperature, max_tokens=max_tokens)
    
    try:
        # Create the model provider based on the model type
        if model.startswith("gpt-") or model.startswith("o1-"):
            # Use OpenAI model provider
            model_provider = OpenAIModel(
                model_id=model,
                api_key=os.environ.get("OPENAI_API_KEY"),
                temperature=temperature
            )
        elif model.startswith("claude-"):
            # Use Anthropic model provider
            from strands.models import AnthropicModel
            model_provider = AnthropicModel(
                model_id=model,
                api_key=os.environ.get("ANTHROPIC_API_KEY"),
                temperature=temperature
            )
        else:
            # Default to OpenAI for unknown models
            model_provider = OpenAIModel(
                model_id=model,
                api_key=os.environ.get("OPENAI_API_KEY"),
                temperature=temperature
            )
        
        # Create the Strands agent with the configured model provider
        agent = Agent(
            model=model_provider,
            system_prompt=config["system_prompt"],
            tools=config["tools"]
        )
        
        logger.info(f"Weather agent created successfully with model: {model}")
        return agent
        
    except Exception as e:
        logger.exception("Failed to create weather agent")
        raise RuntimeError(f"Failed to create weather agent: {str(e)}") from e
