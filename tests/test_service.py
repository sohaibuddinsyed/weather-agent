"""Unit tests for WeatherService class."""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from weather_agent.service import WeatherService
from weather_agent.models import WeatherData, ForecastData, ForecastDay
from weather_agent.exceptions import (
    LocationNotFoundError,
    WeatherServiceError,
    InvalidForecastRangeError
)


@pytest.fixture
def mock_weather_data():
    """Create a mock WeatherData object for testing."""
    return WeatherData(
        location="London",
        country="UK",
        latitude=51.52,
        longitude=-0.11,
        timestamp=datetime(2024, 1, 15, 12, 0, 0),
        temperature_c=10.0,
        temperature_f=50.0,
        feels_like_c=8.0,
        feels_like_f=46.4,
        condition="Partly cloudy",
        condition_code=1003,
        humidity=75,
        wind_speed_kph=15.0,
        wind_speed_mph=9.3,
        wind_direction="SW",
        pressure_mb=1013.0,
        visibility_km=10.0,
        uv_index=2.0
    )


@pytest.fixture
def mock_forecast_data():
    """Create a mock ForecastData object for testing."""
    forecast_day = ForecastDay(
        date=datetime(2024, 1, 16),
        max_temp_c=12.0,
        max_temp_f=53.6,
        min_temp_c=6.0,
        min_temp_f=42.8,
        avg_temp_c=9.0,
        avg_temp_f=48.2,
        condition="Cloudy",
        condition_code=1006,
        precipitation_mm=0.5,
        precipitation_chance=30,
        humidity=80,
        wind_speed_kph=20.0,
        wind_speed_mph=12.4,
        uv_index=1.0
    )
    
    return ForecastData(
        location="London",
        country="UK",
        latitude=51.52,
        longitude=-0.11,
        forecast_days=[forecast_day]
    )


class TestWeatherService:
    """Test suite for WeatherService class."""
    
    def test_init(self):
        """Test WeatherService initialization."""
        service = WeatherService(api_key="test_key", cache_ttl=300)
        assert service.cache.ttl == 300
        assert service.api_client.api_key == "test_key"
    
    def test_get_current_weather_cache_miss(self, mock_weather_data):
        """Test get_current_weather when data is not in cache."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client
        service.api_client.fetch_current_weather = Mock(return_value=mock_weather_data)
        
        # First call should fetch from API
        result = service.get_current_weather("London", "metric")
        
        assert result == mock_weather_data
        service.api_client.fetch_current_weather.assert_called_once_with("London", "metric")
    
    def test_get_current_weather_cache_hit(self, mock_weather_data):
        """Test get_current_weather when data is in cache."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client
        service.api_client.fetch_current_weather = Mock(return_value=mock_weather_data)
        
        # First call to populate cache
        service.get_current_weather("London", "metric")
        
        # Second call should use cache
        result = service.get_current_weather("London", "metric")
        
        assert result == mock_weather_data
        # API should only be called once (first time)
        service.api_client.fetch_current_weather.assert_called_once()
    
    def test_get_current_weather_error_not_cached(self, mock_weather_data):
        """Test that errors are not cached."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client to raise an error first, then succeed
        service.api_client.fetch_current_weather = Mock(
            side_effect=[LocationNotFoundError("Not found"), mock_weather_data]
        )
        
        # First call should raise error
        with pytest.raises(LocationNotFoundError):
            service.get_current_weather("InvalidCity", "metric")
        
        # Second call should try API again (error not cached)
        result = service.get_current_weather("InvalidCity", "metric")
        assert result == mock_weather_data
        assert service.api_client.fetch_current_weather.call_count == 2
    
    def test_get_forecast_cache_miss(self, mock_forecast_data):
        """Test get_forecast when data is not in cache."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client
        service.api_client.fetch_forecast = Mock(return_value=mock_forecast_data)
        
        # First call should fetch from API
        result = service.get_forecast("London", 3, "metric")
        
        assert result == mock_forecast_data
        service.api_client.fetch_forecast.assert_called_once_with("London", 3, "metric")
    
    def test_get_forecast_cache_hit(self, mock_forecast_data):
        """Test get_forecast when data is in cache."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client
        service.api_client.fetch_forecast = Mock(return_value=mock_forecast_data)
        
        # First call to populate cache
        service.get_forecast("London", 3, "metric")
        
        # Second call should use cache
        result = service.get_forecast("London", 3, "metric")
        
        assert result == mock_forecast_data
        # API should only be called once (first time)
        service.api_client.fetch_forecast.assert_called_once()
    
    def test_get_forecast_error_not_cached(self, mock_forecast_data):
        """Test that forecast errors are not cached."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client to raise an error first, then succeed
        service.api_client.fetch_forecast = Mock(
            side_effect=[InvalidForecastRangeError("Invalid range"), mock_forecast_data]
        )
        
        # First call should raise error
        with pytest.raises(InvalidForecastRangeError):
            service.get_forecast("London", 10, "metric")
        
        # Second call should try API again (error not cached)
        result = service.get_forecast("London", 10, "metric")
        assert result == mock_forecast_data
        assert service.api_client.fetch_forecast.call_count == 2
    
    def test_cache_keys_different_for_different_params(self, mock_weather_data):
        """Test that different parameters create different cache keys."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client
        service.api_client.fetch_current_weather = Mock(return_value=mock_weather_data)
        
        # Call with different locations
        service.get_current_weather("London", "metric")
        service.get_current_weather("Paris", "metric")
        
        # Should make two API calls (different cache keys)
        assert service.api_client.fetch_current_weather.call_count == 2
    
    def test_cache_keys_different_for_different_units(self, mock_weather_data):
        """Test that different units create different cache keys."""
        service = WeatherService(api_key="test_key")
        
        # Mock the API client
        service.api_client.fetch_current_weather = Mock(return_value=mock_weather_data)
        
        # Call with different units
        service.get_current_weather("London", "metric")
        service.get_current_weather("London", "imperial")
        
        # Should make two API calls (different cache keys)
        assert service.api_client.fetch_current_weather.call_count == 2


# Property-Based Tests
from hypothesis import given, settings
import hypothesis.strategies as st


# Strategies for generating test data
def valid_locations():
    """Generate valid location strings."""
    return st.sampled_from([
        "London", "New York", "Tokyo", "Paris", "Sydney",
        "Berlin", "Toronto", "Mumbai", "Dubai", "Singapore"
    ])


def valid_units():
    """Generate valid unit strings."""
    return st.sampled_from(["metric", "imperial"])


def valid_day_counts():
    """Generate valid day counts for forecasts."""
    return st.integers(min_value=1, max_value=7)


# Feature: weather-agent, Property 3: Current Weather Response Completeness
@settings(max_examples=100)
@given(
    location=valid_locations(),
    units=valid_units()
)
def test_property_current_weather_completeness(location, units):
    """
    **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6**
    
    Property 3: Current Weather Response Completeness
    For any valid location, when requesting current weather, the returned WeatherData
    should contain all required fields: temperature (both C and F), feels-like temperature
    (both C and F), condition description, humidity, wind speed and direction, and timestamp.
    """
    service = WeatherService(api_key="test_key")
    
    # Create mock weather data
    mock_weather_data = WeatherData(
        location=location,
        country="Test Country",
        latitude=51.52,
        longitude=-0.11,
        timestamp=datetime(2024, 1, 15, 12, 0, 0),
        temperature_c=10.0,
        temperature_f=50.0,
        feels_like_c=8.0,
        feels_like_f=46.4,
        condition="Partly cloudy",
        condition_code=1003,
        humidity=75,
        wind_speed_kph=15.0,
        wind_speed_mph=9.3,
        wind_direction="SW",
        pressure_mb=1013.0,
        visibility_km=10.0,
        uv_index=2.0
    )
    
    # Mock the API client to return mock data
    service.api_client.fetch_current_weather = Mock(return_value=mock_weather_data)
    
    # Get current weather
    result = service.get_current_weather(location, units)
    
    # Verify all required fields are present and not None
    assert result.location is not None
    assert result.country is not None
    assert result.latitude is not None
    assert result.longitude is not None
    assert result.timestamp is not None
    
    # Temperature fields (both C and F)
    assert result.temperature_c is not None
    assert result.temperature_f is not None
    assert result.feels_like_c is not None
    assert result.feels_like_f is not None
    
    # Condition description
    assert result.condition is not None
    assert isinstance(result.condition, str)
    assert len(result.condition) > 0
    
    # Humidity
    assert result.humidity is not None
    assert isinstance(result.humidity, int)
    assert 0 <= result.humidity <= 100
    
    # Wind speed and direction
    assert result.wind_speed_kph is not None
    assert result.wind_speed_mph is not None
    assert result.wind_direction is not None
    assert isinstance(result.wind_direction, str)
    
    # Additional fields
    assert result.pressure_mb is not None
    assert result.visibility_km is not None
    assert result.uv_index is not None


# Feature: weather-agent, Property 4: Forecast Response Completeness
@settings(max_examples=100)
@given(
    location=valid_locations(),
    days=valid_day_counts(),
    units=valid_units()
)
def test_property_forecast_completeness(location, days, units):
    """
    **Validates: Requirements 3.3, 3.4**
    
    Property 4: Forecast Response Completeness
    For any valid location and valid day count (1-7), when requesting a forecast,
    each ForecastDay should contain all required fields: high/low temperatures
    (both C and F), condition description, and precipitation probability.
    """
    service = WeatherService(api_key="test_key")
    
    # Create mock forecast data with the requested number of days
    forecast_days = []
    for i in range(days):
        forecast_day = ForecastDay(
            date=datetime(2024, 1, 16 + i),
            max_temp_c=12.0 + i,
            max_temp_f=53.6 + i * 1.8,
            min_temp_c=6.0 + i,
            min_temp_f=42.8 + i * 1.8,
            avg_temp_c=9.0 + i,
            avg_temp_f=48.2 + i * 1.8,
            condition="Cloudy",
            condition_code=1006,
            precipitation_mm=0.5,
            precipitation_chance=30,
            humidity=80,
            wind_speed_kph=20.0,
            wind_speed_mph=12.4,
            uv_index=1.0
        )
        forecast_days.append(forecast_day)
    
    mock_data = ForecastData(
        location=location,
        country="Test Country",
        latitude=51.52,
        longitude=-0.11,
        forecast_days=forecast_days
    )
    
    # Mock the API client
    service.api_client.fetch_forecast = Mock(return_value=mock_data)
    
    # Get forecast
    result = service.get_forecast(location, days, units)
    
    # Verify forecast data structure
    assert result.location is not None
    assert result.country is not None
    assert result.forecast_days is not None
    assert len(result.forecast_days) > 0
    
    # Verify each forecast day has all required fields
    for forecast_day in result.forecast_days:
        # Date
        assert forecast_day.date is not None
        
        # High/low temperatures (both C and F)
        assert forecast_day.max_temp_c is not None
        assert forecast_day.max_temp_f is not None
        assert forecast_day.min_temp_c is not None
        assert forecast_day.min_temp_f is not None
        assert forecast_day.avg_temp_c is not None
        assert forecast_day.avg_temp_f is not None
        
        # Condition description
        assert forecast_day.condition is not None
        assert isinstance(forecast_day.condition, str)
        assert len(forecast_day.condition) > 0
        
        # Precipitation probability
        assert forecast_day.precipitation_chance is not None
        assert isinstance(forecast_day.precipitation_chance, int)
        assert 0 <= forecast_day.precipitation_chance <= 100
        
        # Additional required fields
        assert forecast_day.precipitation_mm is not None
        assert forecast_day.humidity is not None
        assert forecast_day.wind_speed_kph is not None
        assert forecast_day.wind_speed_mph is not None
        assert forecast_day.uv_index is not None


# Feature: weather-agent, Property 5: Forecast Day Count Accuracy
@settings(max_examples=100)
@given(
    location=valid_locations(),
    days=valid_day_counts(),
    units=valid_units()
)
def test_property_forecast_day_count_accuracy(location, days, units):
    """
    **Validates: Requirements 3.1, 3.2**
    
    Property 5: Forecast Day Count Accuracy
    For any valid location and valid day count N (where 1 ≤ N ≤ 7), when requesting
    a forecast, the returned ForecastData should contain exactly N forecast days.
    """
    service = WeatherService(api_key="test_key")
    
    # Create mock forecast data with exactly the requested number of days
    forecast_days = []
    for i in range(days):
        forecast_day = ForecastDay(
            date=datetime(2024, 1, 16 + i),
            max_temp_c=12.0 + i,
            max_temp_f=53.6 + i * 1.8,
            min_temp_c=6.0 + i,
            min_temp_f=42.8 + i * 1.8,
            avg_temp_c=9.0 + i,
            avg_temp_f=48.2 + i * 1.8,
            condition="Cloudy",
            condition_code=1006,
            precipitation_mm=0.5,
            precipitation_chance=30,
            humidity=80,
            wind_speed_kph=20.0,
            wind_speed_mph=12.4,
            uv_index=1.0
        )
        forecast_days.append(forecast_day)
    
    mock_data = ForecastData(
        location=location,
        country="Test Country",
        latitude=51.52,
        longitude=-0.11,
        forecast_days=forecast_days
    )
    
    # Mock the API client
    service.api_client.fetch_forecast = Mock(return_value=mock_data)
    
    # Get forecast
    result = service.get_forecast(location, days, units)
    
    # Verify the number of forecast days matches the request
    assert len(result.forecast_days) == days, \
        f"Expected {days} forecast days, but got {len(result.forecast_days)}"
    
    # Verify each day is unique (different dates)
    dates = [day.date for day in result.forecast_days]
    assert len(dates) == len(set(dates)), "Forecast days should have unique dates"
