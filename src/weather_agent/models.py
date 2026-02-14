"""Data models for weather agent."""

from dataclasses import dataclass
from datetime import datetime
from typing import List


@dataclass
class WeatherData:
    """Represents current weather conditions for a location."""
    
    location: str
    country: str
    latitude: float
    longitude: float
    timestamp: datetime
    temperature_c: float
    temperature_f: float
    feels_like_c: float
    feels_like_f: float
    condition: str
    condition_code: int
    humidity: int  # percentage
    wind_speed_kph: float
    wind_speed_mph: float
    wind_direction: str
    pressure_mb: float
    visibility_km: float
    uv_index: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "location": self.location,
            "country": self.country,
            "coordinates": {"lat": self.latitude, "lon": self.longitude},
            "timestamp": self.timestamp.isoformat(),
            "temperature": {
                "celsius": self.temperature_c,
                "fahrenheit": self.temperature_f,
                "feels_like_c": self.feels_like_c,
                "feels_like_f": self.feels_like_f
            },
            "condition": self.condition,
            "humidity": self.humidity,
            "wind": {
                "speed_kph": self.wind_speed_kph,
                "speed_mph": self.wind_speed_mph,
                "direction": self.wind_direction
            },
            "pressure_mb": self.pressure_mb,
            "visibility_km": self.visibility_km,
            "uv_index": self.uv_index
        }


@dataclass
class ForecastDay:
    """Represents a single day's weather forecast."""
    
    date: datetime
    max_temp_c: float
    max_temp_f: float
    min_temp_c: float
    min_temp_f: float
    avg_temp_c: float
    avg_temp_f: float
    condition: str
    condition_code: int
    precipitation_mm: float
    precipitation_chance: int  # percentage
    humidity: int
    wind_speed_kph: float
    wind_speed_mph: float
    uv_index: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "date": self.date.strftime("%Y-%m-%d"),
            "temperature": {
                "max_c": self.max_temp_c,
                "max_f": self.max_temp_f,
                "min_c": self.min_temp_c,
                "min_f": self.min_temp_f,
                "avg_c": self.avg_temp_c,
                "avg_f": self.avg_temp_f
            },
            "condition": self.condition,
            "precipitation": {
                "mm": self.precipitation_mm,
                "chance": self.precipitation_chance
            },
            "humidity": self.humidity,
            "wind": {
                "speed_kph": self.wind_speed_kph,
                "speed_mph": self.wind_speed_mph
            },
            "uv_index": self.uv_index
        }


@dataclass
class ForecastData:
    """Represents multi-day forecast data for a location."""
    
    location: str
    country: str
    latitude: float
    longitude: float
    forecast_days: List[ForecastDay]
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "location": self.location,
            "country": self.country,
            "coordinates": {"lat": self.latitude, "lon": self.longitude},
            "forecast": [day.to_dict() for day in self.forecast_days]
        }
