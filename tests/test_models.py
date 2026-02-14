"""Unit tests for weather data models."""

from datetime import datetime
import pytest

from weather_agent.models import WeatherData, ForecastDay, ForecastData


def test_weather_data_creation():
    """Test creating a WeatherData instance with all required fields."""
    timestamp = datetime(2024, 1, 15, 12, 0, 0)
    
    weather = WeatherData(
        location="London",
        country="United Kingdom",
        latitude=51.5074,
        longitude=-0.1278,
        timestamp=timestamp,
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
    
    assert weather.location == "London"
    assert weather.country == "United Kingdom"
    assert weather.temperature_c == 10.0
    assert weather.humidity == 75


def test_weather_data_to_dict():
    """Test WeatherData serialization to dictionary."""
    timestamp = datetime(2024, 1, 15, 12, 0, 0)
    
    weather = WeatherData(
        location="London",
        country="United Kingdom",
        latitude=51.5074,
        longitude=-0.1278,
        timestamp=timestamp,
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
    
    result = weather.to_dict()
    
    # Verify structure
    assert result["location"] == "London"
    assert result["country"] == "United Kingdom"
    assert result["coordinates"]["lat"] == 51.5074
    assert result["coordinates"]["lon"] == -0.1278
    assert result["timestamp"] == "2024-01-15T12:00:00"
    
    # Verify temperature structure
    assert result["temperature"]["celsius"] == 10.0
    assert result["temperature"]["fahrenheit"] == 50.0
    assert result["temperature"]["feels_like_c"] == 8.0
    assert result["temperature"]["feels_like_f"] == 46.4
    
    # Verify condition
    assert result["condition"] == "Partly cloudy"
    assert result["humidity"] == 75
    
    # Verify wind structure
    assert result["wind"]["speed_kph"] == 15.0
    assert result["wind"]["speed_mph"] == 9.3
    assert result["wind"]["direction"] == "SW"
    
    # Verify other fields
    assert result["pressure_mb"] == 1013.0
    assert result["visibility_km"] == 10.0
    assert result["uv_index"] == 2.0


def test_weather_data_to_dict_all_fields_present():
    """Test that to_dict includes all required fields per requirements 2.1-2.6."""
    timestamp = datetime(2024, 1, 15, 12, 0, 0)
    
    weather = WeatherData(
        location="Paris",
        country="France",
        latitude=48.8566,
        longitude=2.3522,
        timestamp=timestamp,
        temperature_c=15.0,
        temperature_f=59.0,
        feels_like_c=14.0,
        feels_like_f=57.2,
        condition="Clear",
        condition_code=1000,
        humidity=60,
        wind_speed_kph=10.0,
        wind_speed_mph=6.2,
        wind_direction="N",
        pressure_mb=1015.0,
        visibility_km=10.0,
        uv_index=3.0
    )
    
    result = weather.to_dict()
    
    # Requirement 2.1: Temperature in both Celsius and Fahrenheit
    assert "temperature" in result
    assert "celsius" in result["temperature"]
    assert "fahrenheit" in result["temperature"]
    
    # Requirement 2.2: Weather condition description
    assert "condition" in result
    
    # Requirement 2.3: Humidity percentage
    assert "humidity" in result
    
    # Requirement 2.4: Wind speed and direction
    assert "wind" in result
    assert "speed_kph" in result["wind"]
    assert "speed_mph" in result["wind"]
    assert "direction" in result["wind"]
    
    # Requirement 2.5: "Feels like" temperature
    assert "feels_like_c" in result["temperature"]
    assert "feels_like_f" in result["temperature"]
    
    # Requirement 2.6: Timestamp of weather data
    assert "timestamp" in result



def test_forecast_day_creation():
    """Test creating a ForecastDay instance with all required fields."""
    date = datetime(2024, 1, 16, 0, 0, 0)
    
    forecast_day = ForecastDay(
        date=date,
        max_temp_c=15.0,
        max_temp_f=59.0,
        min_temp_c=5.0,
        min_temp_f=41.0,
        avg_temp_c=10.0,
        avg_temp_f=50.0,
        condition="Partly cloudy",
        condition_code=1003,
        precipitation_mm=2.5,
        precipitation_chance=40,
        humidity=70,
        wind_speed_kph=12.0,
        wind_speed_mph=7.5,
        uv_index=3.0
    )
    
    assert forecast_day.date == date
    assert forecast_day.max_temp_c == 15.0
    assert forecast_day.min_temp_c == 5.0
    assert forecast_day.condition == "Partly cloudy"
    assert forecast_day.precipitation_chance == 40


def test_forecast_day_to_dict():
    """Test ForecastDay serialization to dictionary."""
    date = datetime(2024, 1, 16, 0, 0, 0)
    
    forecast_day = ForecastDay(
        date=date,
        max_temp_c=15.0,
        max_temp_f=59.0,
        min_temp_c=5.0,
        min_temp_f=41.0,
        avg_temp_c=10.0,
        avg_temp_f=50.0,
        condition="Partly cloudy",
        condition_code=1003,
        precipitation_mm=2.5,
        precipitation_chance=40,
        humidity=70,
        wind_speed_kph=12.0,
        wind_speed_mph=7.5,
        uv_index=3.0
    )
    
    result = forecast_day.to_dict()
    
    # Verify structure
    assert result["date"] == "2024-01-16"
    
    # Verify temperature structure (Requirement 3.3)
    assert result["temperature"]["max_c"] == 15.0
    assert result["temperature"]["max_f"] == 59.0
    assert result["temperature"]["min_c"] == 5.0
    assert result["temperature"]["min_f"] == 41.0
    assert result["temperature"]["avg_c"] == 10.0
    assert result["temperature"]["avg_f"] == 50.0
    
    # Verify condition
    assert result["condition"] == "Partly cloudy"
    
    # Verify precipitation (Requirement 3.4)
    assert result["precipitation"]["mm"] == 2.5
    assert result["precipitation"]["chance"] == 40
    
    # Verify other fields
    assert result["humidity"] == 70
    assert result["wind"]["speed_kph"] == 12.0
    assert result["wind"]["speed_mph"] == 7.5
    assert result["uv_index"] == 3.0


def test_forecast_data_creation():
    """Test creating a ForecastData instance with forecast days."""
    date1 = datetime(2024, 1, 16, 0, 0, 0)
    date2 = datetime(2024, 1, 17, 0, 0, 0)
    
    day1 = ForecastDay(
        date=date1,
        max_temp_c=15.0,
        max_temp_f=59.0,
        min_temp_c=5.0,
        min_temp_f=41.0,
        avg_temp_c=10.0,
        avg_temp_f=50.0,
        condition="Partly cloudy",
        condition_code=1003,
        precipitation_mm=2.5,
        precipitation_chance=40,
        humidity=70,
        wind_speed_kph=12.0,
        wind_speed_mph=7.5,
        uv_index=3.0
    )
    
    day2 = ForecastDay(
        date=date2,
        max_temp_c=18.0,
        max_temp_f=64.4,
        min_temp_c=8.0,
        min_temp_f=46.4,
        avg_temp_c=13.0,
        avg_temp_f=55.4,
        condition="Sunny",
        condition_code=1000,
        precipitation_mm=0.0,
        precipitation_chance=10,
        humidity=65,
        wind_speed_kph=10.0,
        wind_speed_mph=6.2,
        uv_index=4.0
    )
    
    forecast = ForecastData(
        location="London",
        country="United Kingdom",
        latitude=51.5074,
        longitude=-0.1278,
        forecast_days=[day1, day2]
    )
    
    assert forecast.location == "London"
    assert forecast.country == "United Kingdom"
    assert len(forecast.forecast_days) == 2
    assert forecast.forecast_days[0].max_temp_c == 15.0
    assert forecast.forecast_days[1].max_temp_c == 18.0


def test_forecast_data_to_dict():
    """Test ForecastData serialization to dictionary."""
    date1 = datetime(2024, 1, 16, 0, 0, 0)
    date2 = datetime(2024, 1, 17, 0, 0, 0)
    
    day1 = ForecastDay(
        date=date1,
        max_temp_c=15.0,
        max_temp_f=59.0,
        min_temp_c=5.0,
        min_temp_f=41.0,
        avg_temp_c=10.0,
        avg_temp_f=50.0,
        condition="Partly cloudy",
        condition_code=1003,
        precipitation_mm=2.5,
        precipitation_chance=40,
        humidity=70,
        wind_speed_kph=12.0,
        wind_speed_mph=7.5,
        uv_index=3.0
    )
    
    day2 = ForecastDay(
        date=date2,
        max_temp_c=18.0,
        max_temp_f=64.4,
        min_temp_c=8.0,
        min_temp_f=46.4,
        avg_temp_c=13.0,
        avg_temp_f=55.4,
        condition="Sunny",
        condition_code=1000,
        precipitation_mm=0.0,
        precipitation_chance=10,
        humidity=65,
        wind_speed_kph=10.0,
        wind_speed_mph=6.2,
        uv_index=4.0
    )
    
    forecast = ForecastData(
        location="London",
        country="United Kingdom",
        latitude=51.5074,
        longitude=-0.1278,
        forecast_days=[day1, day2]
    )
    
    result = forecast.to_dict()
    
    # Verify location structure
    assert result["location"] == "London"
    assert result["country"] == "United Kingdom"
    assert result["coordinates"]["lat"] == 51.5074
    assert result["coordinates"]["lon"] == -0.1278
    
    # Verify forecast array (Requirements 3.1, 3.2)
    assert "forecast" in result
    assert len(result["forecast"]) == 2
    
    # Verify first day
    assert result["forecast"][0]["date"] == "2024-01-16"
    assert result["forecast"][0]["temperature"]["max_c"] == 15.0
    assert result["forecast"][0]["precipitation"]["chance"] == 40
    
    # Verify second day
    assert result["forecast"][1]["date"] == "2024-01-17"
    assert result["forecast"][1]["temperature"]["max_c"] == 18.0
    assert result["forecast"][1]["precipitation"]["chance"] == 10


def test_forecast_data_all_required_fields():
    """Test that ForecastData includes all required fields per requirements 3.3 and 3.4."""
    date = datetime(2024, 1, 16, 0, 0, 0)
    
    day = ForecastDay(
        date=date,
        max_temp_c=15.0,
        max_temp_f=59.0,
        min_temp_c=5.0,
        min_temp_f=41.0,
        avg_temp_c=10.0,
        avg_temp_f=50.0,
        condition="Partly cloudy",
        condition_code=1003,
        precipitation_mm=2.5,
        precipitation_chance=40,
        humidity=70,
        wind_speed_kph=12.0,
        wind_speed_mph=7.5,
        uv_index=3.0
    )
    
    forecast = ForecastData(
        location="Paris",
        country="France",
        latitude=48.8566,
        longitude=2.3522,
        forecast_days=[day]
    )
    
    result = forecast.to_dict()
    day_dict = result["forecast"][0]
    
    # Requirement 3.3: High and low temperatures
    assert "temperature" in day_dict
    assert "max_c" in day_dict["temperature"]
    assert "max_f" in day_dict["temperature"]
    assert "min_c" in day_dict["temperature"]
    assert "min_f" in day_dict["temperature"]
    
    # Requirement 3.4: Precipitation probability
    assert "precipitation" in day_dict
    assert "chance" in day_dict["precipitation"]
    
    # Also verify condition is present
    assert "condition" in day_dict


# Property-based tests using hypothesis
from hypothesis import given, settings
import hypothesis.strategies as st


# Strategies for generating test data
def valid_coordinates():
    """Generate valid latitude and longitude coordinates."""
    return st.tuples(
        st.floats(min_value=-90.0, max_value=90.0, allow_nan=False, allow_infinity=False),  # latitude
        st.floats(min_value=-180.0, max_value=180.0, allow_nan=False, allow_infinity=False)  # longitude
    )


def valid_temperatures():
    """Generate realistic temperature values in Celsius."""
    return st.floats(min_value=-50.0, max_value=60.0, allow_nan=False, allow_infinity=False)


def valid_percentages():
    """Generate valid percentage values (0-100)."""
    return st.integers(min_value=0, max_value=100)


def valid_wind_speeds():
    """Generate realistic wind speed values in km/h."""
    return st.floats(min_value=0.0, max_value=200.0, allow_nan=False, allow_infinity=False)


def valid_pressure():
    """Generate realistic atmospheric pressure values in mb."""
    return st.floats(min_value=900.0, max_value=1100.0, allow_nan=False, allow_infinity=False)


def valid_visibility():
    """Generate realistic visibility values in km."""
    return st.floats(min_value=0.0, max_value=50.0, allow_nan=False, allow_infinity=False)


def valid_uv_index():
    """Generate valid UV index values."""
    return st.floats(min_value=0.0, max_value=15.0, allow_nan=False, allow_infinity=False)


def weather_data_strategy():
    """Strategy for generating valid WeatherData instances."""
    return st.builds(
        WeatherData,
        location=st.text(min_size=1, max_size=100),
        country=st.text(min_size=1, max_size=100),
        latitude=st.floats(min_value=-90.0, max_value=90.0, allow_nan=False, allow_infinity=False),
        longitude=st.floats(min_value=-180.0, max_value=180.0, allow_nan=False, allow_infinity=False),
        timestamp=st.datetimes(min_value=datetime(2000, 1, 1), max_value=datetime(2100, 12, 31)),
        temperature_c=valid_temperatures(),
        temperature_f=valid_temperatures(),
        feels_like_c=valid_temperatures(),
        feels_like_f=valid_temperatures(),
        condition=st.text(min_size=1, max_size=50),
        condition_code=st.integers(min_value=1000, max_value=1300),
        humidity=valid_percentages(),
        wind_speed_kph=valid_wind_speeds(),
        wind_speed_mph=valid_wind_speeds(),
        wind_direction=st.sampled_from(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
        pressure_mb=valid_pressure(),
        visibility_km=valid_visibility(),
        uv_index=valid_uv_index()
    )


def forecast_day_strategy():
    """Strategy for generating valid ForecastDay instances."""
    return st.builds(
        ForecastDay,
        date=st.datetimes(min_value=datetime(2000, 1, 1), max_value=datetime(2100, 12, 31)),
        max_temp_c=valid_temperatures(),
        max_temp_f=valid_temperatures(),
        min_temp_c=valid_temperatures(),
        min_temp_f=valid_temperatures(),
        avg_temp_c=valid_temperatures(),
        avg_temp_f=valid_temperatures(),
        condition=st.text(min_size=1, max_size=50),
        condition_code=st.integers(min_value=1000, max_value=1300),
        precipitation_mm=st.floats(min_value=0.0, max_value=500.0, allow_nan=False, allow_infinity=False),
        precipitation_chance=valid_percentages(),
        humidity=valid_percentages(),
        wind_speed_kph=valid_wind_speeds(),
        wind_speed_mph=valid_wind_speeds(),
        uv_index=valid_uv_index()
    )


def forecast_data_strategy():
    """Strategy for generating valid ForecastData instances."""
    return st.builds(
        ForecastData,
        location=st.text(min_size=1, max_size=100),
        country=st.text(min_size=1, max_size=100),
        latitude=st.floats(min_value=-90.0, max_value=90.0, allow_nan=False, allow_infinity=False),
        longitude=st.floats(min_value=-180.0, max_value=180.0, allow_nan=False, allow_infinity=False),
        forecast_days=st.lists(forecast_day_strategy(), min_size=1, max_size=7)
    )


# Feature: weather-agent, Property 12: Data Model Serialization Round Trip
@settings(max_examples=100)
@given(weather_data=weather_data_strategy())
def test_property_weather_data_serialization_round_trip(weather_data):
    """
    **Property 12: Data Model Serialization Round Trip**
    **Validates: Requirements 6.1**
    
    For any valid WeatherData object, serializing to dictionary should preserve
    all field values. This ensures data integrity through the system.
    """
    # Serialize to dictionary
    data_dict = weather_data.to_dict()
    
    # Verify all fields are preserved in the dictionary
    assert data_dict["location"] == weather_data.location
    assert data_dict["country"] == weather_data.country
    assert data_dict["coordinates"]["lat"] == weather_data.latitude
    assert data_dict["coordinates"]["lon"] == weather_data.longitude
    assert data_dict["timestamp"] == weather_data.timestamp.isoformat()
    
    # Verify temperature fields
    assert data_dict["temperature"]["celsius"] == weather_data.temperature_c
    assert data_dict["temperature"]["fahrenheit"] == weather_data.temperature_f
    assert data_dict["temperature"]["feels_like_c"] == weather_data.feels_like_c
    assert data_dict["temperature"]["feels_like_f"] == weather_data.feels_like_f
    
    # Verify condition
    assert data_dict["condition"] == weather_data.condition
    assert data_dict["humidity"] == weather_data.humidity
    
    # Verify wind fields
    assert data_dict["wind"]["speed_kph"] == weather_data.wind_speed_kph
    assert data_dict["wind"]["speed_mph"] == weather_data.wind_speed_mph
    assert data_dict["wind"]["direction"] == weather_data.wind_direction
    
    # Verify other fields
    assert data_dict["pressure_mb"] == weather_data.pressure_mb
    assert data_dict["visibility_km"] == weather_data.visibility_km
    assert data_dict["uv_index"] == weather_data.uv_index


# Feature: weather-agent, Property 12: Data Model Serialization Round Trip
@settings(max_examples=100)
@given(forecast_day=forecast_day_strategy())
def test_property_forecast_day_serialization_round_trip(forecast_day):
    """
    **Property 12: Data Model Serialization Round Trip**
    **Validates: Requirements 6.1**
    
    For any valid ForecastDay object, serializing to dictionary should preserve
    all field values. This ensures data integrity through the system.
    """
    # Serialize to dictionary
    day_dict = forecast_day.to_dict()
    
    # Verify date
    assert day_dict["date"] == forecast_day.date.strftime("%Y-%m-%d")
    
    # Verify temperature fields
    assert day_dict["temperature"]["max_c"] == forecast_day.max_temp_c
    assert day_dict["temperature"]["max_f"] == forecast_day.max_temp_f
    assert day_dict["temperature"]["min_c"] == forecast_day.min_temp_c
    assert day_dict["temperature"]["min_f"] == forecast_day.min_temp_f
    assert day_dict["temperature"]["avg_c"] == forecast_day.avg_temp_c
    assert day_dict["temperature"]["avg_f"] == forecast_day.avg_temp_f
    
    # Verify condition
    assert day_dict["condition"] == forecast_day.condition
    
    # Verify precipitation fields
    assert day_dict["precipitation"]["mm"] == forecast_day.precipitation_mm
    assert day_dict["precipitation"]["chance"] == forecast_day.precipitation_chance
    
    # Verify other fields
    assert day_dict["humidity"] == forecast_day.humidity
    assert day_dict["wind"]["speed_kph"] == forecast_day.wind_speed_kph
    assert day_dict["wind"]["speed_mph"] == forecast_day.wind_speed_mph
    assert day_dict["uv_index"] == forecast_day.uv_index


# Feature: weather-agent, Property 12: Data Model Serialization Round Trip
@settings(max_examples=100)
@given(forecast_data=forecast_data_strategy())
def test_property_forecast_data_serialization_round_trip(forecast_data):
    """
    **Property 12: Data Model Serialization Round Trip**
    **Validates: Requirements 6.1**
    
    For any valid ForecastData object, serializing to dictionary should preserve
    all field values. This ensures data integrity through the system.
    """
    # Serialize to dictionary
    data_dict = forecast_data.to_dict()
    
    # Verify location fields
    assert data_dict["location"] == forecast_data.location
    assert data_dict["country"] == forecast_data.country
    assert data_dict["coordinates"]["lat"] == forecast_data.latitude
    assert data_dict["coordinates"]["lon"] == forecast_data.longitude
    
    # Verify forecast days count
    assert len(data_dict["forecast"]) == len(forecast_data.forecast_days)
    
    # Verify each forecast day is properly serialized
    for i, day in enumerate(forecast_data.forecast_days):
        day_dict = data_dict["forecast"][i]
        
        # Verify date
        assert day_dict["date"] == day.date.strftime("%Y-%m-%d")
        
        # Verify temperature fields
        assert day_dict["temperature"]["max_c"] == day.max_temp_c
        assert day_dict["temperature"]["max_f"] == day.max_temp_f
        assert day_dict["temperature"]["min_c"] == day.min_temp_c
        assert day_dict["temperature"]["min_f"] == day.min_temp_f
        
        # Verify condition
        assert day_dict["condition"] == day.condition
        
        # Verify precipitation
        assert day_dict["precipitation"]["chance"] == day.precipitation_chance
