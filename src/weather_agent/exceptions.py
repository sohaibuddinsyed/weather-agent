"""Custom exceptions for the weather agent.

This module defines the exception hierarchy for weather agent errors,
providing specific exception types for different error conditions.
"""


class WeatherAgentError(Exception):
    """Base exception for weather agent errors.
    
    All custom exceptions in the weather agent inherit from this base class,
    allowing for easy catching of all weather-related errors.
    """
    pass


class LocationNotFoundError(WeatherAgentError):
    """Raised when a location cannot be resolved.
    
    This exception is raised when the weather API cannot find or resolve
    the provided location identifier (city name, coordinates, or zip code).
    """
    pass


class WeatherServiceError(WeatherAgentError):
    """Raised when weather service encounters an error.
    
    This exception is raised for general weather service failures, including
    network errors, API failures, and other service-level issues.
    """
    pass


class AuthenticationError(WeatherAgentError):
    """Raised when API authentication fails.
    
    This exception is raised when the API key is invalid, missing, or
    authentication with the weather service provider fails.
    """
    pass


class RateLimitError(WeatherAgentError):
    """Raised when API rate limit is exceeded.
    
    This exception is raised when too many requests have been made to the
    weather API within the allowed time period.
    """
    pass


class InvalidForecastRangeError(WeatherAgentError):
    """Raised when forecast days parameter is out of valid range.
    
    This exception is raised when the requested number of forecast days
    is outside the valid range (typically 1-7 days).
    """
    pass
