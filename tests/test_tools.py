"""Unit tests for weather tool functions."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from weather_agent.tools import get_current_weather, get_weather_forecast, get_weather_service
from weather_agent.models import WeatherData, ForecastData, ForecastDay
from weather_agent.exceptions import (
    LocationNotFoundError,
    WeatherServiceError,
    RateLimitError,
    AuthenticationError,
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
        condition="Sunny",
        condition_code=1000,
        precipitation_mm=0.0,
        precipitation_chance=10,
        humidity=70,
        wind_speed_kph=12.0,
        wind_speed_mph=7.5,
        uv_index=3.0
    )
    
    return ForecastData(
        location="London",
        country="UK",
        latitude=51.52,
        longitude=-0.11,
        forecast_days=[forecast_day]
    )


@pytest.fixture(autouse=True)
def reset_weather_service():
    """Reset the global weather service instance before each test."""
    import weather_agent.tools
    weather_agent.tools._weather_service = None
    yield
    weather_agent.tools._weather_service = None


class TestGetCurrentWeather:
    """Tests for get_current_weather tool function."""
    
    def test_successful_weather_retrieval(self, mock_weather_data):
        """Test successful current weather retrieval."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.return_value = mock_weather_data
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("London", "metric")
            
            assert result["success"] is True
            assert "data" in result
            assert result["data"]["location"] == "London"
            assert result["data"]["temperature"]["celsius"] == 10.0
            mock_service.get_current_weather.assert_called_once_with("London", "metric")
    
    def test_default_units_parameter(self, mock_weather_data):
        """Test that units parameter defaults to 'metric'."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.return_value = mock_weather_data
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("London")
            
            assert result["success"] is True
            mock_service.get_current_weather.assert_called_once_with("London", "metric")
    
    def test_imperial_units(self, mock_weather_data):
        """Test weather retrieval with imperial units."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.return_value = mock_weather_data
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("New York", "imperial")
            
            assert result["success"] is True
            mock_service.get_current_weather.assert_called_once_with("New York", "imperial")
    
    def test_location_not_found_error(self):
        """Test handling of LocationNotFoundError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.side_effect = LocationNotFoundError("Location not found")
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("InvalidCity123")
            
            assert result["success"] is False
            assert result["error"] == "location_not_found"
            assert "couldn't find weather data" in result["message"]
            assert "InvalidCity123" in result["message"]
    
    def test_rate_limit_error(self):
        """Test handling of RateLimitError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.side_effect = RateLimitError("Rate limit exceeded")
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("London")
            
            assert result["success"] is False
            assert result["error"] == "rate_limit"
            assert "too many requests" in result["message"]
    
    def test_authentication_error(self):
        """Test handling of AuthenticationError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.side_effect = AuthenticationError("Invalid API key")
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("London")
            
            assert result["success"] is False
            assert result["error"] == "authentication"
            assert "authentication" in result["message"]
    
    def test_weather_service_error(self):
        """Test handling of WeatherServiceError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.side_effect = WeatherServiceError("Service unavailable")
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("London")
            
            assert result["success"] is False
            assert result["error"] == "service_error"
            assert "unavailable" in result["message"]
    
    def test_unexpected_error(self):
        """Test handling of unexpected exceptions."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.side_effect = ValueError("Unexpected error")
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("London")
            
            assert result["success"] is False
            assert result["error"] == "unexpected"
            assert "unexpected" in result["message"].lower()
    
    def test_response_structure(self, mock_weather_data):
        """Test that response has correct structure with all required fields."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_current_weather.return_value = mock_weather_data
            mock_get_service.return_value = mock_service
            
            result = get_current_weather("London")
            
            assert result["success"] is True
            data = result["data"]
            
            # Check top-level fields
            assert "location" in data
            assert "country" in data
            assert "coordinates" in data
            assert "timestamp" in data
            
            # Check temperature fields
            assert "temperature" in data
            assert "celsius" in data["temperature"]
            assert "fahrenheit" in data["temperature"]
            assert "feels_like_c" in data["temperature"]
            assert "feels_like_f" in data["temperature"]
            
            # Check other required fields
            assert "condition" in data
            assert "humidity" in data
            assert "wind" in data
            assert "pressure_mb" in data
            assert "visibility_km" in data
            assert "uv_index" in data


class TestGetWeatherForecast:
    """Tests for get_weather_forecast tool function."""
    
    def test_successful_forecast_retrieval(self, mock_forecast_data):
        """Test successful forecast retrieval."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.return_value = mock_forecast_data
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London", 3, "metric")
            
            assert result["success"] is True
            assert "data" in result
            assert result["data"]["location"] == "London"
            assert "forecast" in result["data"]
            mock_service.get_forecast.assert_called_once_with("London", 3, "metric")
    
    def test_default_parameters(self, mock_forecast_data):
        """Test that days defaults to 3 and units defaults to 'metric'."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.return_value = mock_forecast_data
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London")
            
            assert result["success"] is True
            mock_service.get_forecast.assert_called_once_with("London", 3, "metric")
    
    def test_custom_days_parameter(self, mock_forecast_data):
        """Test forecast with custom number of days."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.return_value = mock_forecast_data
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("Paris", days=5)
            
            assert result["success"] is True
            mock_service.get_forecast.assert_called_once_with("Paris", 5, "metric")
    
    def test_imperial_units(self, mock_forecast_data):
        """Test forecast with imperial units."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.return_value = mock_forecast_data
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("New York", 7, "imperial")
            
            assert result["success"] is True
            mock_service.get_forecast.assert_called_once_with("New York", 7, "imperial")
    
    def test_invalid_forecast_range_error(self):
        """Test handling of InvalidForecastRangeError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.side_effect = InvalidForecastRangeError("Invalid range")
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London", days=10)
            
            assert result["success"] is False
            assert result["error"] == "invalid_range"
            assert "1-7 days" in result["message"]
            assert "10" in result["message"]
    
    def test_location_not_found_error(self):
        """Test handling of LocationNotFoundError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.side_effect = LocationNotFoundError("Location not found")
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("InvalidCity123")
            
            assert result["success"] is False
            assert result["error"] == "location_not_found"
            assert "couldn't find weather data" in result["message"]
    
    def test_rate_limit_error(self):
        """Test handling of RateLimitError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.side_effect = RateLimitError("Rate limit exceeded")
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London")
            
            assert result["success"] is False
            assert result["error"] == "rate_limit"
            assert "too many requests" in result["message"]
    
    def test_authentication_error(self):
        """Test handling of AuthenticationError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.side_effect = AuthenticationError("Invalid API key")
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London")
            
            assert result["success"] is False
            assert result["error"] == "authentication"
            assert "authentication" in result["message"]
    
    def test_weather_service_error(self):
        """Test handling of WeatherServiceError."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.side_effect = WeatherServiceError("Service unavailable")
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London")
            
            assert result["success"] is False
            assert result["error"] == "service_error"
            assert "unavailable" in result["message"]
    
    def test_unexpected_error(self):
        """Test handling of unexpected exceptions."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.side_effect = ValueError("Unexpected error")
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London")
            
            assert result["success"] is False
            assert result["error"] == "unexpected"
            assert "unexpected" in result["message"].lower()
    
    def test_response_structure(self, mock_forecast_data):
        """Test that response has correct structure with all required fields."""
        with patch('weather_agent.tools.get_weather_service') as mock_get_service:
            mock_service = Mock()
            mock_service.get_forecast.return_value = mock_forecast_data
            mock_get_service.return_value = mock_service
            
            result = get_weather_forecast("London")
            
            assert result["success"] is True
            data = result["data"]
            
            # Check top-level fields
            assert "location" in data
            assert "country" in data
            assert "coordinates" in data
            assert "forecast" in data
            assert isinstance(data["forecast"], list)
            
            # Check forecast day structure
            if len(data["forecast"]) > 0:
                day = data["forecast"][0]
                assert "date" in day
                assert "temperature" in day
                assert "condition" in day
                assert "precipitation" in day
                assert "humidity" in day
                assert "wind" in day
                assert "uv_index" in day


class TestGetWeatherService:
    """Tests for get_weather_service helper function."""
    
    def test_creates_service_with_env_vars(self):
        """Test that service is created with environment variables."""
        with patch.dict('os.environ', {'WEATHER_API_KEY': 'test_key', 'WEATHER_CACHE_TTL': '300'}):
            with patch('weather_agent.tools.WeatherService') as mock_service_class:
                mock_service_instance = Mock()
                mock_service_class.return_value = mock_service_instance
                
                service = get_weather_service()
                
                assert service == mock_service_instance
                mock_service_class.assert_called_once_with(api_key='test_key', cache_ttl=300)
    
    def test_uses_default_cache_ttl(self):
        """Test that default cache TTL is used when not specified."""
        with patch.dict('os.environ', {'WEATHER_API_KEY': 'test_key'}, clear=True):
            with patch('weather_agent.tools.WeatherService') as mock_service_class:
                mock_service_instance = Mock()
                mock_service_class.return_value = mock_service_instance
                
                # Reset global service
                import weather_agent.tools
                weather_agent.tools._weather_service = None
                
                service = get_weather_service()
                
                mock_service_class.assert_called_once_with(api_key='test_key', cache_ttl=600)
    
    def test_raises_error_when_api_key_missing(self):
        """Test that ValueError is raised when API key is missing."""
        with patch.dict('os.environ', {}, clear=True):
            # Reset global service
            import weather_agent.tools
            weather_agent.tools._weather_service = None
            
            with pytest.raises(ValueError, match="WEATHER_API_KEY"):
                get_weather_service()
    
    def test_returns_same_instance_on_multiple_calls(self):
        """Test that the same service instance is returned on multiple calls."""
        with patch.dict('os.environ', {'WEATHER_API_KEY': 'test_key'}):
            with patch('weather_agent.tools.WeatherService') as mock_service_class:
                mock_service_instance = Mock()
                mock_service_class.return_value = mock_service_instance
                
                # Reset global service
                import weather_agent.tools
                weather_agent.tools._weather_service = None
                
                service1 = get_weather_service()
                service2 = get_weather_service()
                
                assert service1 is service2
                # Should only be called once
                mock_service_class.assert_called_once()
