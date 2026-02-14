"""Unit and property-based tests for weather cache."""

import time
import pytest
from hypothesis import given, settings
import hypothesis.strategies as st

from weather_agent.cache import WeatherCache


# Unit Tests

def test_cache_initialization():
    """Test cache initialization with default and custom TTL."""
    # Default TTL
    cache = WeatherCache()
    assert cache.ttl == 600
    assert len(cache.cache) == 0
    assert len(cache.timestamps) == 0
    
    # Custom TTL
    cache = WeatherCache(ttl=300)
    assert cache.ttl == 300


def test_cache_set_and_get():
    """Test basic cache set and get operations."""
    cache = WeatherCache(ttl=600)
    
    # Set a value
    cache.set("test_key", "test_value")
    
    # Get the value
    result = cache.get("test_key")
    assert result == "test_value"


def test_cache_miss():
    """Test cache miss returns None."""
    cache = WeatherCache(ttl=600)
    
    # Get non-existent key
    result = cache.get("nonexistent_key")
    assert result is None


def test_cache_expiration():
    """Test that cached values expire after TTL."""
    cache = WeatherCache(ttl=1)  # 1 second TTL
    
    # Set a value
    cache.set("test_key", "test_value")
    
    # Immediately get it - should work
    result = cache.get("test_key")
    assert result == "test_value"
    
    # Wait for expiration
    time.sleep(1.1)
    
    # Get expired value - should return None
    result = cache.get("test_key")
    assert result is None
    
    # Verify expired entry was removed
    assert "test_key" not in cache.cache
    assert "test_key" not in cache.timestamps


def test_cache_clear():
    """Test clearing all cached data."""
    cache = WeatherCache(ttl=600)
    
    # Set multiple values
    cache.set("key1", "value1")
    cache.set("key2", "value2")
    cache.set("key3", "value3")
    
    # Verify they exist
    assert cache.get("key1") == "value1"
    assert cache.get("key2") == "value2"
    assert cache.get("key3") == "value3"
    
    # Clear cache
    cache.clear()
    
    # Verify all values are gone
    assert cache.get("key1") is None
    assert cache.get("key2") is None
    assert cache.get("key3") is None
    assert len(cache.cache) == 0
    assert len(cache.timestamps) == 0


def test_cache_overwrite():
    """Test that setting the same key overwrites the previous value."""
    cache = WeatherCache(ttl=600)
    
    # Set initial value
    cache.set("test_key", "value1")
    assert cache.get("test_key") == "value1"
    
    # Overwrite with new value
    cache.set("test_key", "value2")
    assert cache.get("test_key") == "value2"


def test_cache_multiple_keys():
    """Test cache with multiple different keys."""
    cache = WeatherCache(ttl=600)
    
    # Set multiple values
    cache.set("location:london", {"temp": 15})
    cache.set("location:paris", {"temp": 18})
    cache.set("location:tokyo", {"temp": 22})
    
    # Verify all can be retrieved
    assert cache.get("location:london") == {"temp": 15}
    assert cache.get("location:paris") == {"temp": 18}
    assert cache.get("location:tokyo") == {"temp": 22}


def test_cache_with_complex_objects():
    """Test caching complex objects like dictionaries and lists."""
    cache = WeatherCache(ttl=600)
    
    # Cache a dictionary
    weather_data = {
        "location": "London",
        "temperature": 15.0,
        "conditions": ["cloudy", "windy"]
    }
    cache.set("weather:london", weather_data)
    
    # Retrieve and verify
    result = cache.get("weather:london")
    assert result == weather_data
    assert result["location"] == "London"
    assert result["conditions"] == ["cloudy", "windy"]


def test_cache_hit_within_ttl():
    """Test that cache hit works correctly within TTL period."""
    cache = WeatherCache(ttl=2)  # 2 second TTL
    
    # Set a value
    cache.set("test_key", "test_value")
    
    # Wait less than TTL
    time.sleep(0.5)
    
    # Should still be cached
    result = cache.get("test_key")
    assert result == "test_value"
    
    # Wait a bit more but still within TTL
    time.sleep(0.5)
    
    # Should still be cached
    result = cache.get("test_key")
    assert result == "test_value"


# Property-Based Tests

# Feature: weather-agent, Property 7: Cache Effectiveness
@settings(max_examples=100)
@given(
    location=st.text(min_size=1, max_size=50),
    units=st.sampled_from(["metric", "imperial"]),
    weather_data=st.dictionaries(
        keys=st.text(min_size=1, max_size=20),
        values=st.one_of(st.floats(allow_nan=False, allow_infinity=False), st.text(min_size=1, max_size=50))
    )
)
def test_property_cache_effectiveness(location, units, weather_data):
    """
    **Property 7: Cache Effectiveness**
    **Validates: Requirements 6.4**
    
    For any location, when requesting data twice within the cache TTL period,
    the second request should return cached data without making a new API call.
    This property verifies that the cache correctly stores and retrieves data.
    """
    cache = WeatherCache(ttl=600)
    
    # Create cache key
    cache_key = f"current:{location}:{units}"
    
    # First request - cache miss
    cached_result = cache.get(cache_key)
    assert cached_result is None
    
    # Store data in cache (simulating API response)
    cache.set(cache_key, weather_data)
    
    # Second request - should be cache hit
    cached_result = cache.get(cache_key)
    assert cached_result is not None
    assert cached_result == weather_data


@settings(max_examples=100)
@given(
    key=st.text(min_size=1, max_size=100),
    value=st.one_of(
        st.text(min_size=0, max_size=100),
        st.integers(),
        st.floats(allow_nan=False, allow_infinity=False),
        st.dictionaries(st.text(min_size=1, max_size=20), st.integers()),
        st.lists(st.integers(), max_size=10)
    )
)
def test_property_cache_stores_any_value(key, value):
    """
    Property: Cache should correctly store and retrieve any type of value.
    
    For any key-value pair, the cache should store the value and return
    the exact same value when retrieved.
    """
    cache = WeatherCache(ttl=600)
    
    # Store value
    cache.set(key, value)
    
    # Retrieve value
    result = cache.get(key)
    
    # Should match exactly
    assert result == value


@settings(max_examples=50)
@given(
    keys=st.lists(st.text(min_size=1, max_size=50), min_size=1, max_size=20, unique=True),
    values=st.lists(st.integers(), min_size=1, max_size=20)
)
def test_property_cache_multiple_keys_independence(keys, values):
    """
    Property: Multiple cache entries should be independent.
    
    For any set of key-value pairs, each entry should be stored and
    retrieved independently without affecting other entries.
    """
    cache = WeatherCache(ttl=600)
    
    # Ensure we have matching keys and values
    pairs = list(zip(keys, values))
    
    # Store all key-value pairs
    for key, value in pairs:
        cache.set(key, value)
    
    # Verify all can be retrieved correctly
    for key, expected_value in pairs:
        result = cache.get(key)
        assert result == expected_value


@settings(max_examples=50)
@given(
    key=st.text(min_size=1, max_size=50),
    value1=st.integers(),
    value2=st.integers()
)
def test_property_cache_overwrite_updates_value(key, value1, value2):
    """
    Property: Setting the same key twice should overwrite the previous value.
    
    For any key, setting it multiple times should always store the most
    recent value.
    """
    cache = WeatherCache(ttl=600)
    
    # Set first value
    cache.set(key, value1)
    assert cache.get(key) == value1
    
    # Overwrite with second value
    cache.set(key, value2)
    result = cache.get(key)
    
    # Should return the second value
    assert result == value2
    assert result != value1 or value1 == value2  # Handle case where values are equal


@settings(max_examples=50)
@given(
    keys=st.lists(st.text(min_size=1, max_size=50), min_size=1, max_size=10, unique=True),
    values=st.lists(st.integers(), min_size=1, max_size=10)
)
def test_property_cache_clear_removes_all(keys, values):
    """
    Property: Clearing the cache should remove all entries.
    
    For any set of cached entries, calling clear() should remove all of them.
    """
    cache = WeatherCache(ttl=600)
    
    # Store entries
    pairs = list(zip(keys, values))
    for key, value in pairs:
        cache.set(key, value)
    
    # Verify entries exist
    for key, _ in pairs:
        assert cache.get(key) is not None
    
    # Clear cache
    cache.clear()
    
    # Verify all entries are gone
    for key, _ in pairs:
        assert cache.get(key) is None
