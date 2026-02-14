"""Weather service layer that integrates caching and API client."""
"""Weather service layer that integrates caching and API client."""

import logging
from typing import Optional

from .cache import WeatherCache
from .api_client import WeatherAPIClient
from .models import WeatherData, ForecastData
from .exceptions import WeatherAgentError

# Configure logging
logger = logging.getLogger(__name__)


class WeatherService:
    """Weather service that manages API communication and caching.
    
    This service layer sits between the tools and the API client, providing
    caching functionality to minimize API calls and logging for debugging.
    """
    
    def __init__(self, api_key: str, cache_ttl: int = 600):
        """Initialize weather service.
        
        Args:
            api_key: API key for weather provider
            cache_ttl: Cache time-to-live in seconds (default 10 minutes)
        """
        self.cache = WeatherCache(ttl=cache_ttl)
        self.api_client = WeatherAPIClient(api_key)
        logger.info(f"WeatherService initialized with cache TTL: {cache_ttl}s")
    
    def get_current_weather(self, location: str, units: str = "metric") -> WeatherData:
        """Retrieve current weather with caching.
        
        Args:
            location: Location identifier (city name, coordinates, or zip code)
            units: Temperature units - "metric" (Celsius) or "imperial" (Fahrenheit)
            
        Returns:
            WeatherData object with current weather conditions
            
        Raises:
            LocationNotFoundError: If location cannot be resolved
            WeatherServiceError: If weather data cannot be retrieved
        """
        cache_key = f"current:{location}:{units}"
        
        # Check cache first
        cached_data = self.cache.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for current weather: {location}")
            return cached_data
        
        logger.info(f"Cache miss for current weather: {location}, fetching from API")
        
        try:
            # Fetch from API
            data = self.api_client.fetch_current_weather(location, units)
            
            # Cache the result
            self.cache.set(cache_key, data)
            logger.info(f"Successfully fetched and cached current weather for: {location}")
            
            return data
        except WeatherAgentError as e:
            # Log the error but don't cache it
            logger.error(f"Error fetching current weather for {location}: {type(e).__name__}: {str(e)}")
            raise
        except Exception as e:
            # Log unexpected errors
            logger.exception(f"Unexpected error fetching current weather for {location}")
            raise
    
    def get_forecast(self, location: str, days: int = 3, units: str = "metric") -> ForecastData:
        """Retrieve weather forecast with caching.
        
        Args:
            location: Location identifier (city name, coordinates, or zip code)
            days: Number of days to forecast (1-7)
            units: Temperature units - "metric" or "imperial"
            
        Returns:
            ForecastData object with daily forecasts
            
        Raises:
            LocationNotFoundError: If location cannot be resolved
            InvalidForecastRangeError: If days is out of valid range
            WeatherServiceError: If forecast data cannot be retrieved
        """
        cache_key = f"forecast:{location}:{days}:{units}"
        
        # Check cache first
        cached_data = self.cache.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for forecast: {location}, {days} days")
            return cached_data
        
        logger.info(f"Cache miss for forecast: {location}, {days} days, fetching from API")
        
        try:
            # Fetch from API
            data = self.api_client.fetch_forecast(location, days, units)
            
            # Cache the result
            self.cache.set(cache_key, data)
            logger.info(f"Successfully fetched and cached forecast for: {location}, {days} days")
            
            return data
        except WeatherAgentError as e:
            # Log the error but don't cache it
            logger.error(f"Error fetching forecast for {location}: {type(e).__name__}: {str(e)}")
            raise
        except Exception as e:
            # Log unexpected errors
            logger.exception(f"Unexpected error fetching forecast for {location}")
            raise
