"""Weather tools for Strands agent.

This module provides tool functions that the Strands agent can call to retrieve
weather information. Each tool wraps the weather service layer and provides
comprehensive error handling with user-friendly error messages.
"""

import logging
import os
from typing import Dict, Any

from strands import tool

from .service import WeatherService
from .exceptions import (
    LocationNotFoundError,
    RateLimitError,
    WeatherServiceError,
    AuthenticationError,
    InvalidForecastRangeError,
)

# Configure logging
logger = logging.getLogger(__name__)

# Global weather service instance
_weather_service = None


def get_weather_service() -> WeatherService:
    """Get or create the global weather service instance.
    
    Returns:
        WeatherService instance configured with API key from environment
        
    Raises:
        ValueError: If WEATHER_API_KEY environment variable is not set
    """
    global _weather_service
    
    if _weather_service is None:
        api_key = os.environ.get("WEATHER_API_KEY")
        if not api_key:
            raise ValueError("WEATHER_API_KEY environment variable is required")
        
        cache_ttl = int(os.environ.get("WEATHER_CACHE_TTL", "600"))
        _weather_service = WeatherService(api_key=api_key, cache_ttl=cache_ttl)
        logger.info("Weather service initialized")
    
    return _weather_service


@tool
def get_current_weather(location: str, units: str = "metric") -> Dict[str, Any]:
    """Retrieve current weather conditions for a location.
    
    This tool fetches real-time weather data including temperature, humidity,
    wind conditions, and more for any location worldwide. The location can be
    specified as a city name, geographic coordinates, or zip/postal code.
    
    Args:
        location: Location identifier. Can be:
            - City name: "London" or "London, UK"
            - Coordinates: "51.5074,-0.1278" (latitude,longitude)
            - Zip code: "10001" or "SW1A 1AA"
        units: Temperature units - "metric" for Celsius or "imperial" for Fahrenheit.
            Default is "metric".
    
    Returns:
        Dictionary with structure:
        {
            "success": True,
            "data": {
                "location": str,
                "country": str,
                "coordinates": {"lat": float, "lon": float},
                "timestamp": str (ISO format),
                "temperature": {
                    "celsius": float,
                    "fahrenheit": float,
                    "feels_like_c": float,
                    "feels_like_f": float
                },
                "condition": str,
                "humidity": int,
                "wind": {
                    "speed_kph": float,
                    "speed_mph": float,
                    "direction": str
                },
                "pressure_mb": float,
                "visibility_km": float,
                "uv_index": float
            }
        }
        
        Or on error:
        {
            "success": False,
            "error": str (error type),
            "message": str (user-friendly error message)
        }
    
    Examples:
        >>> get_current_weather("London")
        {"success": True, "data": {...}}
        
        >>> get_current_weather("51.5074,-0.1278", "imperial")
        {"success": True, "data": {...}}
        
        >>> get_current_weather("InvalidCity123")
        {"success": False, "error": "location_not_found", "message": "..."}
    """
    try:
        service = get_weather_service()
        data = service.get_current_weather(location, units)
        logger.info(f"Successfully retrieved current weather for: {location}")
        return {"success": True, "data": data.to_dict()}
    
    except LocationNotFoundError as e:
        logger.warning(f"Location not found: {location}")
        return {
            "success": False,
            "error": "location_not_found",
            "message": f"I couldn't find weather data for '{location}'. Please check the spelling or try a different format (e.g., 'London, UK' or '51.5074,-0.1278')."
        }
    
    except RateLimitError as e:
        logger.warning(f"Rate limit exceeded for location: {location}")
        return {
            "success": False,
            "error": "rate_limit",
            "message": "I've made too many requests to the weather service. Please try again in a few minutes."
        }
    
    except AuthenticationError as e:
        logger.error(f"Authentication error: {str(e)}")
        return {
            "success": False,
            "error": "authentication",
            "message": "There's a problem with the weather service authentication. Please contact support."
        }
    
    except WeatherServiceError as e:
        logger.error(f"Weather service error for {location}: {str(e)}")
        return {
            "success": False,
            "error": "service_error",
            "message": "The weather service is currently unavailable. Please check your internet connection and try again."
        }
    
    except Exception as e:
        logger.exception(f"Unexpected error in get_current_weather for {location}")
        return {
            "success": False,
            "error": "unexpected",
            "message": "Something unexpected happened. Please try your request again."
        }



@tool
def get_weather_forecast(location: str, days: int = 3, units: str = "metric") -> Dict[str, Any]:
    """Retrieve weather forecast for a location.
    
    This tool fetches weather predictions for future days, including daily high/low
    temperatures, weather conditions, and precipitation probability. Forecasts are
    available for up to 7 days in the future.
    
    Args:
        location: Location identifier. Can be:
            - City name: "London" or "London, UK"
            - Coordinates: "51.5074,-0.1278" (latitude,longitude)
            - Zip code: "10001" or "SW1A 1AA"
        days: Number of days to forecast (1-7). Default is 3.
        units: Temperature units - "metric" for Celsius or "imperial" for Fahrenheit.
            Default is "metric".
    
    Returns:
        Dictionary with structure:
        {
            "success": True,
            "data": {
                "location": str,
                "country": str,
                "coordinates": {"lat": float, "lon": float},
                "forecast": [
                    {
                        "date": str (YYYY-MM-DD),
                        "temperature": {
                            "max_c": float,
                            "max_f": float,
                            "min_c": float,
                            "min_f": float,
                            "avg_c": float,
                            "avg_f": float
                        },
                        "condition": str,
                        "precipitation": {
                            "mm": float,
                            "chance": int (percentage)
                        },
                        "humidity": int,
                        "wind": {
                            "speed_kph": float,
                            "speed_mph": float
                        },
                        "uv_index": float
                    },
                    ...
                ]
            }
        }
        
        Or on error:
        {
            "success": False,
            "error": str (error type),
            "message": str (user-friendly error message)
        }
    
    Examples:
        >>> get_weather_forecast("London")
        {"success": True, "data": {"forecast": [...]}}
        
        >>> get_weather_forecast("Paris", days=5, units="imperial")
        {"success": True, "data": {"forecast": [...]}}
        
        >>> get_weather_forecast("London", days=10)
        {"success": False, "error": "invalid_range", "message": "..."}
    """
    try:
        service = get_weather_service()
        data = service.get_forecast(location, days, units)
        logger.info(f"Successfully retrieved {days}-day forecast for: {location}")
        return {"success": True, "data": data.to_dict()}
    
    except InvalidForecastRangeError as e:
        logger.warning(f"Invalid forecast range requested: {days} days")
        return {
            "success": False,
            "error": "invalid_range",
            "message": f"I can only provide forecasts for 1-7 days. You requested {days} days. Please try again with a valid number of days."
        }
    
    except LocationNotFoundError as e:
        logger.warning(f"Location not found: {location}")
        return {
            "success": False,
            "error": "location_not_found",
            "message": f"I couldn't find weather data for '{location}'. Please check the spelling or try a different format (e.g., 'London, UK' or '51.5074,-0.1278')."
        }
    
    except RateLimitError as e:
        logger.warning(f"Rate limit exceeded for location: {location}")
        return {
            "success": False,
            "error": "rate_limit",
            "message": "I've made too many requests to the weather service. Please try again in a few minutes."
        }
    
    except AuthenticationError as e:
        logger.error(f"Authentication error: {str(e)}")
        return {
            "success": False,
            "error": "authentication",
            "message": "There's a problem with the weather service authentication. Please contact support."
        }
    
    except WeatherServiceError as e:
        logger.error(f"Weather service error for {location}: {str(e)}")
        return {
            "success": False,
            "error": "service_error",
            "message": "The weather service is currently unavailable. Please check your internet connection and try again."
        }
    
    except Exception as e:
        logger.exception(f"Unexpected error in get_weather_forecast for {location}")
        return {
            "success": False,
            "error": "unexpected",
            "message": "Something unexpected happened. Please try your request again."
        }
