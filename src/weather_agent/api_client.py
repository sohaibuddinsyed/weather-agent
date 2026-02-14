"""Weather API client for communicating with external weather services."""

import requests
import logging
from datetime import datetime
from typing import Dict, Any

from .models import WeatherData, ForecastData, ForecastDay
from .exceptions import (
    LocationNotFoundError,
    AuthenticationError,
    RateLimitError,
    WeatherServiceError,
    InvalidForecastRangeError
)

# Configure logging
logger = logging.getLogger(__name__)


class WeatherAPIClient:
    """Client for interacting with the WeatherAPI.com service.
    
    This client handles all direct communication with the external weather API,
    including request formatting, error handling, and response parsing.
    """
    
    # Class-level request counter
    _request_count = 0
    
    def __init__(self, api_key: str, base_url: str = "https://api.weatherapi.com/v1"):
        """Initialize the weather API client.
        
        Args:
            api_key: API key for authentication with the weather service
            base_url: Base URL for the weather API (default: WeatherAPI.com)
        """
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
    
    @classmethod
    def get_request_count(cls) -> int:
        """Get the total number of API requests made.
        
        Returns:
            Total number of requests made to the weather API
        """
        return cls._request_count
    
    @classmethod
    def reset_request_count(cls) -> None:
        """Reset the request counter to zero."""
        cls._request_count = 0
    
    def _log_api_usage(self, response: requests.Response, endpoint: str) -> None:
        """Log API usage information from response headers.
        
        Args:
            response: HTTP response object
            endpoint: API endpoint that was called
        """
        # Increment request counter
        WeatherAPIClient._request_count += 1
        
        # Log basic request info
        logger.info(f"Weather API request #{self._request_count} to {endpoint}")
        
        # Check for rate limit headers (WeatherAPI.com specific)
        # Note: WeatherAPI.com doesn't always return these headers
        if 'X-RateLimit-Limit' in response.headers:
            limit = response.headers.get('X-RateLimit-Limit')
            remaining = response.headers.get('X-RateLimit-Remaining', 'unknown')
            logger.info(f"Weather API rate limit: {remaining}/{limit} requests remaining")
        
        # Log any quota or usage information if available
        if 'X-Quota-Limit' in response.headers:
            quota_limit = response.headers.get('X-Quota-Limit')
            quota_used = response.headers.get('X-Quota-Used', 'unknown')
            logger.info(f"Weather API quota: {quota_used}/{quota_limit} used")
    
    def fetch_current_weather(self, location: str, units: str = "metric") -> WeatherData:
        """Fetch current weather conditions from the API.
        
        Args:
            location: Location identifier (city name, coordinates, or zip code)
            units: Temperature units - "metric" (Celsius) or "imperial" (Fahrenheit)
            
        Returns:
            WeatherData object with current weather conditions
            
        Raises:
            LocationNotFoundError: If the location cannot be found
            AuthenticationError: If API authentication fails
            RateLimitError: If API rate limit is exceeded
            WeatherServiceError: For other API or network errors
        """
        endpoint = f"{self.base_url}/current.json"
        params = {
            "key": self.api_key,
            "q": location,
            "aqi": "no"
        }
        
        try:
            response = self.session.get(endpoint, params=params, timeout=10)
        except requests.exceptions.Timeout:
            raise WeatherServiceError("Request timed out. Please check your internet connection and try again.")
        except requests.exceptions.ConnectionError:
            raise WeatherServiceError("Connection error. Please check your internet connection and try again.")
        except requests.exceptions.RequestException as e:
            raise WeatherServiceError(f"Network error: {str(e)}")
        
        # Log API usage
        self._log_api_usage(response, "current.json")
        
        # Handle HTTP status codes
        if response.status_code == 200:
            return self._parse_current_weather(response.json(), units)
        elif response.status_code == 400:
            raise LocationNotFoundError(f"Invalid location format: {location}")
        elif response.status_code == 401:
            raise AuthenticationError("Invalid API key")
        elif response.status_code == 403:
            raise AuthenticationError("API key is disabled or invalid")
        elif response.status_code == 404:
            raise LocationNotFoundError(f"Location not found: {location}")
        elif response.status_code == 429:
            raise RateLimitError("API rate limit exceeded. Please try again in a few minutes.")
        elif response.status_code >= 500:
            raise WeatherServiceError(f"Weather service is currently unavailable (HTTP {response.status_code})")
        else:
            raise WeatherServiceError(f"API error: HTTP {response.status_code}")
    
    def fetch_forecast(self, location: str, days: int, units: str = "metric") -> ForecastData:
        """Fetch weather forecast from the API.
        
        Args:
            location: Location identifier (city name, coordinates, or zip code)
            days: Number of days to forecast (must be between 1 and 7)
            units: Temperature units - "metric" (Celsius) or "imperial" (Fahrenheit)
            
        Returns:
            ForecastData object with daily forecasts
            
        Raises:
            InvalidForecastRangeError: If days is outside the valid range (1-7)
            LocationNotFoundError: If the location cannot be found
            AuthenticationError: If API authentication fails
            RateLimitError: If API rate limit is exceeded
            WeatherServiceError: For other API or network errors
        """
        # Validate day range before making API call
        if days < 1 or days > 7:
            raise InvalidForecastRangeError(f"Days must be between 1 and 7, got {days}")
        
        endpoint = f"{self.base_url}/forecast.json"
        params = {
            "key": self.api_key,
            "q": location,
            "days": days,
            "aqi": "no"
        }
        
        try:
            response = self.session.get(endpoint, params=params, timeout=10)
        except requests.exceptions.Timeout:
            raise WeatherServiceError("Request timed out. Please check your internet connection and try again.")
        except requests.exceptions.ConnectionError:
            raise WeatherServiceError("Connection error. Please check your internet connection and try again.")
        except requests.exceptions.RequestException as e:
            raise WeatherServiceError(f"Network error: {str(e)}")
        
        # Log API usage
        self._log_api_usage(response, "forecast.json")
        
        # Handle HTTP status codes
        if response.status_code == 200:
            return self._parse_forecast(response.json(), units)
        elif response.status_code == 400:
            raise LocationNotFoundError(f"Invalid location format: {location}")
        elif response.status_code == 401:
            raise AuthenticationError("Invalid API key")
        elif response.status_code == 403:
            raise AuthenticationError("API key is disabled or invalid")
        elif response.status_code == 404:
            raise LocationNotFoundError(f"Location not found: {location}")
        elif response.status_code == 429:
            raise RateLimitError("API rate limit exceeded. Please try again in a few minutes.")
        elif response.status_code >= 500:
            raise WeatherServiceError(f"Weather service is currently unavailable (HTTP {response.status_code})")
        else:
            raise WeatherServiceError(f"API error: HTTP {response.status_code}")
    
    def _parse_current_weather(self, data: Dict[str, Any], units: str) -> WeatherData:
        """Parse API response into WeatherData object.
        
        Args:
            data: JSON response from the weather API
            units: Temperature units for reference (not used as API returns both)
            
        Returns:
            WeatherData object with parsed weather information
        """
        location_data = data["location"]
        current_data = data["current"]
        
        # Parse timestamp
        timestamp = datetime.fromtimestamp(current_data["last_updated_epoch"])
        
        return WeatherData(
            location=location_data["name"],
            country=location_data["country"],
            latitude=location_data["lat"],
            longitude=location_data["lon"],
            timestamp=timestamp,
            temperature_c=current_data["temp_c"],
            temperature_f=current_data["temp_f"],
            feels_like_c=current_data["feelslike_c"],
            feels_like_f=current_data["feelslike_f"],
            condition=current_data["condition"]["text"],
            condition_code=current_data["condition"]["code"],
            humidity=current_data["humidity"],
            wind_speed_kph=current_data["wind_kph"],
            wind_speed_mph=current_data["wind_mph"],
            wind_direction=current_data["wind_dir"],
            pressure_mb=current_data["pressure_mb"],
            visibility_km=current_data["vis_km"],
            uv_index=current_data["uv"]
        )
    
    def _parse_forecast(self, data: Dict[str, Any], units: str) -> ForecastData:
        """Parse API forecast response into ForecastData object.
        
        Args:
            data: JSON response from the weather API
            units: Temperature units for reference (not used as API returns both)
            
        Returns:
            ForecastData object with parsed forecast information
        """
        location_data = data["location"]
        forecast_data = data["forecast"]["forecastday"]
        
        forecast_days = []
        for day_data in forecast_data:
            day = day_data["day"]
            
            # Parse date
            date = datetime.strptime(day_data["date"], "%Y-%m-%d")
            
            forecast_day = ForecastDay(
                date=date,
                max_temp_c=day["maxtemp_c"],
                max_temp_f=day["maxtemp_f"],
                min_temp_c=day["mintemp_c"],
                min_temp_f=day["mintemp_f"],
                avg_temp_c=day["avgtemp_c"],
                avg_temp_f=day["avgtemp_f"],
                condition=day["condition"]["text"],
                condition_code=day["condition"]["code"],
                precipitation_mm=day["totalprecip_mm"],
                precipitation_chance=day["daily_chance_of_rain"],
                humidity=day["avghumidity"],
                wind_speed_kph=day["maxwind_kph"],
                wind_speed_mph=day["maxwind_mph"],
                uv_index=day["uv"]
            )
            forecast_days.append(forecast_day)
        
        return ForecastData(
            location=location_data["name"],
            country=location_data["country"],
            latitude=location_data["lat"],
            longitude=location_data["lon"],
            forecast_days=forecast_days
        )
