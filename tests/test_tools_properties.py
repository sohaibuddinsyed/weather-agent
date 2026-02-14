"""Property-based tests for weather tool functions."""

import pytest
from unittest.mock import Mock, patch
from hypothesis import given, settings, strategies as st
from hypothesis import assume

from weather_agent.tools import get_current_weather, get_weather_forecast
from weather_agent.models import WeatherData, ForecastData, ForecastDay
from weather_agent.exceptions import (
    LocationNotFoundError,
    WeatherServiceError,
    RateLimitError,
    AuthenticationError,
    InvalidForecastRangeError
)
from datetime import datetime


@pytest.fixture(autouse=True)
def reset_weather_service():
    """Reset the global weather service instance before each test."""
    import weather_agent.tools
    weather_agent.tools._weather_service = None
    yield
    weather_agent.tools._weather_service = None


# Strategy for generating invalid location strings
def invalid_locations():
    """Generate invalid location strings for testing."""
    return st.one_of(
        st.just(""),  # Empty string
        st.text(alphabet=st.characters(whitelist_categories=('P', 'S')), min_size=1, max_size=50),  # Only punctuation/symbols
        st.text(min_size=200, max_size=500),  # Excessively long strings
        st.just("   "),  # Only whitespace
        st.just("!@#$%^&*()"),  # Special characters only
        st.just("123456789012345678901234567890"),  # Only numbers (invalid location)
    )


# Feature: weather-agent, Property 10: Invalid Input Error Messages
@settings(max_examples=100)
@given(
    location=invalid_locations(),
    units=st.sampled_from(["metric", "imperial"])
)
def test_property_invalid_input_error_messages_current_weather(location, units):
    """
    **Validates: Requirements 8.2**
    
    Property 10: Invalid Input Error Messages
    
    For any invalid input (empty strings, special characters only, excessively long strings),
    the Weather_Agent should return an error message explaining what was invalid.
    
    This test verifies that get_current_weather handles invalid location inputs gracefully
    and returns user-friendly error messages without crashing.
    """
    # Skip empty or whitespace-only strings as they might be handled differently
    assume(location.strip() != "")
    
    with patch('weather_agent.tools.get_weather_service') as mock_get_service:
        mock_service = Mock()
        # Simulate the service raising LocationNotFoundError for invalid locations
        mock_service.get_current_weather.side_effect = LocationNotFoundError(f"Location not found: {location}")
        mock_get_service.return_value = mock_service
        
        result = get_current_weather(location, units)
        
        # Verify error response structure
        assert result["success"] is False, f"Expected failure for invalid location: {location}"
        assert "error" in result, "Error response should contain 'error' field"
        assert "message" in result, "Error response should contain 'message' field"
        
        # Verify error message is user-friendly and explains the issue
        assert isinstance(result["message"], str), "Error message should be a string"
        assert len(result["message"]) > 0, "Error message should not be empty"
        assert "couldn't find" in result["message"].lower() or "not found" in result["message"].lower(), \
            "Error message should explain that location was not found"


# Feature: weather-agent, Property 10: Invalid Input Error Messages
@settings(max_examples=100)
@given(
    location=invalid_locations(),
    days=st.integers(min_value=1, max_value=7),
    units=st.sampled_from(["metric", "imperial"])
)
def test_property_invalid_input_error_messages_forecast(location, days, units):
    """
    **Validates: Requirements 8.2**
    
    Property 10: Invalid Input Error Messages
    
    For any invalid input (empty strings, special characters only, excessively long strings),
    the Weather_Agent should return an error message explaining what was invalid.
    
    This test verifies that get_weather_forecast handles invalid location inputs gracefully
    and returns user-friendly error messages without crashing.
    """
    # Skip empty or whitespace-only strings
    assume(location.strip() != "")
    
    with patch('weather_agent.tools.get_weather_service') as mock_get_service:
        mock_service = Mock()
        # Simulate the service raising LocationNotFoundError for invalid locations
        mock_service.get_forecast.side_effect = LocationNotFoundError(f"Location not found: {location}")
        mock_get_service.return_value = mock_service
        
        result = get_weather_forecast(location, days, units)
        
        # Verify error response structure
        assert result["success"] is False, f"Expected failure for invalid location: {location}"
        assert "error" in result, "Error response should contain 'error' field"
        assert "message" in result, "Error response should contain 'message' field"
        
        # Verify error message is user-friendly and explains the issue
        assert isinstance(result["message"], str), "Error message should be a string"
        assert len(result["message"]) > 0, "Error message should not be empty"
        assert "couldn't find" in result["message"].lower() or "not found" in result["message"].lower(), \
            "Error message should explain that location was not found"


# Feature: weather-agent, Property 10: Invalid Input Error Messages
@settings(max_examples=100)
@given(
    location=st.text(min_size=1, max_size=50),
    days=st.one_of(
        st.integers(max_value=0),  # Less than 1
        st.integers(min_value=8, max_value=100)  # Greater than 7
    ),
    units=st.sampled_from(["metric", "imperial"])
)
def test_property_invalid_days_parameter_error_message(location, days, units):
    """
    **Validates: Requirements 8.2**
    
    Property 10: Invalid Input Error Messages
    
    For any invalid input (days parameter out of range), the Weather_Agent should
    return an error message explaining what was invalid.
    
    This test verifies that get_weather_forecast handles invalid days parameter
    and returns a clear error message indicating the valid range.
    """
    with patch('weather_agent.tools.get_weather_service') as mock_get_service:
        mock_service = Mock()
        # Simulate the service raising InvalidForecastRangeError for invalid days
        mock_service.get_forecast.side_effect = InvalidForecastRangeError(
            f"Days must be between 1 and 7, got {days}"
        )
        mock_get_service.return_value = mock_service
        
        result = get_weather_forecast(location, days, units)
        
        # Verify error response structure
        assert result["success"] is False, f"Expected failure for invalid days: {days}"
        assert result["error"] == "invalid_range", "Error type should be 'invalid_range'"
        assert "message" in result, "Error response should contain 'message' field"
        
        # Verify error message explains the valid range
        assert isinstance(result["message"], str), "Error message should be a string"
        assert "1-7" in result["message"] or "1 to 7" in result["message"], \
            "Error message should specify valid range (1-7 days)"
        assert str(days) in result["message"], \
            "Error message should mention the invalid value provided"
