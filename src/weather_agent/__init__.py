"""Weather Agent - An AI weather assistant built with Strands SDK."""

__version__ = "0.1.0"

from .models import WeatherData, ForecastData, ForecastDay
from .exceptions import (
    WeatherAgentError,
    LocationNotFoundError,
    WeatherServiceError,
    AuthenticationError,
    RateLimitError,
    InvalidForecastRangeError
)
from .cache import WeatherCache
from .api_client import WeatherAPIClient
from .service import WeatherService
from .tools import get_current_weather, get_weather_forecast
from .agent import create_weather_agent, get_agent_config

__all__ = [
    "WeatherData",
    "ForecastData",
    "ForecastDay",
    "WeatherAgentError",
    "LocationNotFoundError",
    "WeatherServiceError",
    "AuthenticationError",
    "RateLimitError",
    "InvalidForecastRangeError",
    "WeatherCache",
    "WeatherAPIClient",
    "WeatherService",
    "get_current_weather",
    "get_weather_forecast",
    "create_weather_agent",
    "get_agent_config",
]
