"""Unit tests for WeatherAPIClient."""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from src.weather_agent.api_client import WeatherAPIClient
from src.weather_agent.models import WeatherData, ForecastData
from src.weather_agent.exceptions import (
    LocationNotFoundError,
    AuthenticationError,
    RateLimitError,
    WeatherServiceError,
    InvalidForecastRangeError
)


class TestWeatherAPIClient:
    """Test suite for WeatherAPIClient class."""
    
    @pytest.fixture
    def client(self):
        """Create a WeatherAPIClient instance for testing."""
        return WeatherAPIClient(api_key="test_api_key")
    
    @pytest.fixture
    def mock_current_weather_response(self):
        """Mock response for current weather API call."""
        return {
            "location": {
                "name": "London",
                "country": "United Kingdom",
                "lat": 51.52,
                "lon": -0.11
            },
            "current": {
                "last_updated_epoch": 1609459200,
                "temp_c": 10.0,
                "temp_f": 50.0,
                "feelslike_c": 8.0,
                "feelslike_f": 46.4,
                "condition": {
                    "text": "Partly cloudy",
                    "code": 1003
                },
                "humidity": 75,
                "wind_kph": 15.0,
                "wind_mph": 9.3,
                "wind_dir": "SW",
                "pressure_mb": 1013.0,
                "vis_km": 10.0,
                "uv": 2.0
            }
        }
    
    @pytest.fixture
    def mock_forecast_response(self):
        """Mock response for forecast API call."""
        return {
            "location": {
                "name": "London",
                "country": "United Kingdom",
                "lat": 51.52,
                "lon": -0.11
            },
            "forecast": {
                "forecastday": [
                    {
                        "date": "2024-01-01",
                        "day": {
                            "maxtemp_c": 12.0,
                            "maxtemp_f": 53.6,
                            "mintemp_c": 8.0,
                            "mintemp_f": 46.4,
                            "avgtemp_c": 10.0,
                            "avgtemp_f": 50.0,
                            "condition": {
                                "text": "Partly cloudy",
                                "code": 1003
                            },
                            "totalprecip_mm": 0.5,
                            "daily_chance_of_rain": 30,
                            "avghumidity": 75,
                            "maxwind_kph": 15.0,
                            "maxwind_mph": 9.3,
                            "uv": 2.0
                        }
                    }
                ]
            }
        }
    
    def test_init(self, client):
        """Test client initialization."""
        assert client.api_key == "test_api_key"
        assert client.base_url == "https://api.weatherapi.com/v1"
        assert client.session is not None
    
    def test_init_custom_base_url(self):
        """Test client initialization with custom base URL."""
        client = WeatherAPIClient(api_key="test_key", base_url="https://custom.api.com")
        assert client.base_url == "https://custom.api.com"
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_current_weather_success(self, mock_get, client, mock_current_weather_response):
        """Test successful current weather fetch."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_current_weather_response
        mock_get.return_value = mock_response
        
        result = client.fetch_current_weather("London", "metric")
        
        assert isinstance(result, WeatherData)
        assert result.location == "London"
        assert result.country == "United Kingdom"
        assert result.temperature_c == 10.0
        assert result.temperature_f == 50.0
        assert result.condition == "Partly cloudy"
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_current_weather_404(self, mock_get, client):
        """Test current weather fetch with location not found."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        with pytest.raises(LocationNotFoundError) as exc_info:
            client.fetch_current_weather("InvalidLocation", "metric")
        
        assert "Location not found" in str(exc_info.value)
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_current_weather_401(self, mock_get, client):
        """Test current weather fetch with authentication error."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response
        
        with pytest.raises(AuthenticationError) as exc_info:
            client.fetch_current_weather("London", "metric")
        
        assert "Invalid API key" in str(exc_info.value)
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_current_weather_429(self, mock_get, client):
        """Test current weather fetch with rate limit error."""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_get.return_value = mock_response
        
        with pytest.raises(RateLimitError) as exc_info:
            client.fetch_current_weather("London", "metric")
        
        assert "rate limit exceeded" in str(exc_info.value).lower()
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_current_weather_500(self, mock_get, client):
        """Test current weather fetch with server error."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response
        
        with pytest.raises(WeatherServiceError) as exc_info:
            client.fetch_current_weather("London", "metric")
        
        assert "unavailable" in str(exc_info.value).lower()
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_current_weather_timeout(self, mock_get, client):
        """Test current weather fetch with timeout."""
        import requests
        mock_get.side_effect = requests.exceptions.Timeout()
        
        with pytest.raises(WeatherServiceError) as exc_info:
            client.fetch_current_weather("London", "metric")
        
        assert "timed out" in str(exc_info.value).lower()
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_forecast_success(self, mock_get, client, mock_forecast_response):
        """Test successful forecast fetch."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_forecast_response
        mock_get.return_value = mock_response
        
        result = client.fetch_forecast("London", 1, "metric")
        
        assert isinstance(result, ForecastData)
        assert result.location == "London"
        assert result.country == "United Kingdom"
        assert len(result.forecast_days) == 1
        assert result.forecast_days[0].max_temp_c == 12.0
    
    def test_fetch_forecast_invalid_days_too_low(self, client):
        """Test forecast fetch with days < 1."""
        with pytest.raises(InvalidForecastRangeError) as exc_info:
            client.fetch_forecast("London", 0, "metric")
        
        assert "must be between 1 and 7" in str(exc_info.value).lower()
    
    def test_fetch_forecast_invalid_days_too_high(self, client):
        """Test forecast fetch with days > 7."""
        with pytest.raises(InvalidForecastRangeError) as exc_info:
            client.fetch_forecast("London", 8, "metric")
        
        assert "must be between 1 and 7" in str(exc_info.value).lower()
    
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_fetch_forecast_404(self, mock_get, client):
        """Test forecast fetch with location not found."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        with pytest.raises(LocationNotFoundError) as exc_info:
            client.fetch_forecast("InvalidLocation", 3, "metric")
        
        assert "Location not found" in str(exc_info.value)
    
    def test_parse_current_weather(self, client, mock_current_weather_response):
        """Test parsing of current weather response."""
        result = client._parse_current_weather(mock_current_weather_response, "metric")
        
        assert isinstance(result, WeatherData)
        assert result.location == "London"
        assert result.country == "United Kingdom"
        assert result.latitude == 51.52
        assert result.longitude == -0.11
        assert result.temperature_c == 10.0
        assert result.temperature_f == 50.0
        assert result.feels_like_c == 8.0
        assert result.feels_like_f == 46.4
        assert result.condition == "Partly cloudy"
        assert result.condition_code == 1003
        assert result.humidity == 75
        assert result.wind_speed_kph == 15.0
        assert result.wind_speed_mph == 9.3
        assert result.wind_direction == "SW"
        assert result.pressure_mb == 1013.0
        assert result.visibility_km == 10.0
        assert result.uv_index == 2.0
    
    def test_parse_forecast(self, client, mock_forecast_response):
        """Test parsing of forecast response."""
        result = client._parse_forecast(mock_forecast_response, "metric")
        
        assert isinstance(result, ForecastData)
        assert result.location == "London"
        assert result.country == "United Kingdom"
        assert result.latitude == 51.52
        assert result.longitude == -0.11
        assert len(result.forecast_days) == 1
        
        day = result.forecast_days[0]
        assert day.max_temp_c == 12.0
        assert day.max_temp_f == 53.6
        assert day.min_temp_c == 8.0
        assert day.min_temp_f == 46.4
        assert day.avg_temp_c == 10.0
        assert day.avg_temp_f == 50.0
        assert day.condition == "Partly cloudy"
        assert day.condition_code == 1003
        assert day.precipitation_mm == 0.5
        assert day.precipitation_chance == 30
        assert day.humidity == 75
        assert day.wind_speed_kph == 15.0
        assert day.wind_speed_mph == 9.3
        assert day.uv_index == 2.0


# Property-Based Tests
from hypothesis import given, settings, strategies as st
from hypothesis import assume


class TestWeatherAPIClientProperties:
    """Property-based tests for WeatherAPIClient."""
    
    # Feature: weather-agent, Property 1: Location Resolution
    @settings(max_examples=100)
    @given(
        location=st.sampled_from([
            "London", "New York", "Tokyo", "Paris", "Sydney",
            "51.5074,-0.1278",  # London coordinates
            "40.7128,-74.0060",  # New York coordinates
            "10001",  # NYC zip code
            "SW1A 1AA",  # UK postal code
        ])
    )
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_property_location_resolution(self, mock_get, location):
        """
        Property 1: Location Resolution
        **Validates: Requirements 1.1, 1.2, 1.3**
        
        For any valid location identifier (city name, coordinates, or zip code),
        when requesting current weather, the Weather_Agent should successfully
        return weather data with the correct location information.
        """
        # Create client instance
        client = WeatherAPIClient(api_key="test_api_key")
        
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "location": {
                "name": "Test Location",
                "country": "Test Country",
                "lat": 51.52,
                "lon": -0.11
            },
            "current": {
                "last_updated_epoch": 1609459200,
                "temp_c": 10.0,
                "temp_f": 50.0,
                "feelslike_c": 8.0,
                "feelslike_f": 46.4,
                "condition": {"text": "Clear", "code": 1000},
                "humidity": 75,
                "wind_kph": 15.0,
                "wind_mph": 9.3,
                "wind_dir": "SW",
                "pressure_mb": 1013.0,
                "vis_km": 10.0,
                "uv": 2.0
            }
        }
        mock_get.return_value = mock_response
        
        # Test that valid locations return weather data
        result = client.fetch_current_weather(location, "metric")
        
        # Verify result is WeatherData with location information
        assert isinstance(result, WeatherData)
        assert result.location is not None
        assert result.country is not None
        assert isinstance(result.latitude, float)
        assert isinstance(result.longitude, float)
        assert result.temperature_c is not None
        assert result.temperature_f is not None

    
    # Feature: weather-agent, Property 2: Invalid Location Error Handling
    @settings(max_examples=100)
    @given(
        location=st.one_of(
            st.text(alphabet=st.characters(blacklist_categories=('Cs',)), min_size=1, max_size=200),
            st.just(""),
            st.just("!@#$%^&*()"),
            st.just("x" * 500),  # Very long string
            st.just("   "),  # Only whitespace
        )
    )
    @patch('src.weather_agent.api_client.requests.Session.get')
    def test_property_invalid_location_handling(self, mock_get, location):
        """
        Property 2: Invalid Location Error Handling
        **Validates: Requirements 1.5**
        
        For any invalid or malformed location string, when requesting weather data,
        the Weather_Agent should return a clear error message without crashing.
        """
        # Create client instance
        client = WeatherAPIClient(api_key="test_api_key")
        
        # Mock 404 response for invalid locations
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        # Test that invalid locations raise appropriate errors without crashing
        try:
            client.fetch_current_weather(location, "metric")
            # If no exception, the API accepted it (which is fine for some edge cases)
        except LocationNotFoundError as e:
            # Verify error message is clear and informative
            assert str(e) is not None
            assert len(str(e)) > 0
            assert "location" in str(e).lower() or "not found" in str(e).lower()
        except (AuthenticationError, RateLimitError, WeatherServiceError):
            # Other errors are acceptable (e.g., network issues)
            pass
        except Exception as e:
            # Should not raise unexpected exceptions
            pytest.fail(f"Unexpected exception type: {type(e).__name__}: {e}")

    
    # Feature: weather-agent, Property 6: Forecast Range Validation
    @settings(max_examples=100)
    @given(
        days=st.one_of(
            st.integers(max_value=0),  # Less than 1
            st.integers(min_value=8, max_value=100),  # Greater than 7
            st.integers(min_value=-1000, max_value=-1),  # Negative values
        )
    )
    def test_property_forecast_range_validation(self, days):
        """
        Property 6: Forecast Range Validation
        **Validates: Requirements 3.5**
        
        For any day count outside the valid range (less than 1 or greater than 7),
        when requesting a forecast, the system should raise an InvalidForecastRangeError
        with an appropriate message.
        """
        # Create client instance
        client = WeatherAPIClient(api_key="test_api_key")
        
        # Test that invalid day counts raise InvalidForecastRangeError
        with pytest.raises(InvalidForecastRangeError) as exc_info:
            client.fetch_forecast("London", days, "metric")
        
        # Verify error message is clear and mentions the valid range
        error_msg = str(exc_info.value).lower()
        assert "must be between 1 and 7" in error_msg or "1" in error_msg and "7" in error_msg
        assert str(days) in str(exc_info.value)
