# Design Document: Weather Agent

## Overview

The Weather Agent is an AI-powered conversational agent built using the Strands SDK that provides weather information for any location worldwide. The agent uses natural language processing to understand user queries, retrieves weather data from external APIs, and formats responses in a user-friendly manner.

The system follows a tool-based architecture where the agent can call weather retrieval functions to fetch data, then synthesizes natural language responses. The design emphasizes modularity, error resilience, and clear separation between the agent logic, weather data retrieval, and response formatting.

### Required API Keys and Subscriptions

To run this weather agent, you will need:

1. **Weather API Key** (Required)
   - **Recommended Provider**: WeatherAPI.com
   - **Free Tier**: 1 million calls/month (more than sufficient for development and small-scale use)
   - **Sign up**: https://www.weatherapi.com/signup.aspx
   - **Cost**: Free tier available, paid plans start at $4/month for higher limits
   - **Alternative Providers**: OpenWeatherMap, Tomorrow.io, Visual Crossing
   
2. **LLM API Key** (Required - depends on model choice)
   - **For OpenAI models (gpt-4o-mini, gpt-4o)**:
     - Sign up at https://platform.openai.com/signup
     - Cost: gpt-4o-mini is ~$0.15 per 1M input tokens, $0.60 per 1M output tokens
     - Requires credit card for API access
   
   - **For Anthropic models (Claude)**:
     - Sign up at https://console.anthropic.com/
     - Cost: Claude 3.5 Haiku is ~$0.80 per 1M input tokens, $4.00 per 1M output tokens
     - Requires credit card for API access

3. **Strands SDK** (Check licensing)
   - Verify if Strands SDK requires a license or API key
   - Check Strands documentation for setup requirements

### Environment Variables

The agent requires these environment variables:

```bash
# Weather API
WEATHER_API_KEY=your_weatherapi_key_here
WEATHER_API_BASE_URL=https://api.weatherapi.com/v1  # optional, has default

# LLM API (choose one based on model)
OPENAI_API_KEY=your_openai_key_here  # if using OpenAI models
ANTHROPIC_API_KEY=your_anthropic_key_here  # if using Claude models

# Strands SDK (if required)
STRANDS_API_KEY=your_strands_key_here  # check Strands documentation

# Optional Configuration
WEATHER_CACHE_TTL=600  # cache duration in seconds (default: 10 minutes)
AGENT_MODEL=gpt-4o-mini  # model to use (default: gpt-4o-mini)
```

### Cost Estimation

For typical usage (assuming 1000 weather queries per month):

- **Weather API**: Free (well within 1M calls/month limit)
- **LLM API** (gpt-4o-mini): ~$0.50-2.00/month depending on conversation length
- **Total**: Under $5/month for moderate usage with free weather API tier

## Architecture

The system consists of four main layers:

1. **Agent Layer (Strands SDK)**: Handles conversation management, intent understanding, and response generation
2. **Tool Layer**: Provides callable functions for weather data operations
3. **Weather Service Layer**: Manages communication with external weather APIs
4. **Data Layer**: Handles data models, validation, and caching

```mermaid
graph TD
    User[User] --> Agent[Strands Agent]
    Agent --> Tools[Weather Tools]
    Tools --> WeatherService[Weather Service]
    WeatherService --> Cache[Cache Layer]
    WeatherService --> API[Weather API Provider]
    Cache --> WeatherService
    API --> WeatherService
    WeatherService --> Tools
    Tools --> Agent
    Agent --> User
```

The agent operates in a request-response cycle:
1. User sends a natural language query
2. Agent interprets the query and determines required information
3. Agent calls appropriate weather tools with extracted parameters
4. Tools invoke the weather service to retrieve data
5. Weather service checks cache, then queries external API if needed
6. Data flows back through the layers
7. Agent synthesizes a natural language response

## Components and Interfaces

### 1. Strands Agent Configuration

The agent is configured with system instructions, available tools, conversation settings, and model selection.

```python
agent_config = {
    "name": "Weather Agent",
    "description": "An AI agent that provides weather information for any location",
    "model": "gpt-4o-mini",  # or "gpt-4o", "claude-3-5-sonnet-20241022", etc.
    "system_prompt": """You are a helpful weather assistant. You can provide current weather 
    conditions and forecasts for any location worldwide. When users ask about weather, use the 
    available tools to retrieve accurate data. Always specify the location and time period clearly. 
    Format responses in a friendly, conversational manner.""",
    "tools": [
        "get_current_weather",
        "get_weather_forecast"
    ],
    "temperature": 0.7,
    "max_tokens": 500
}
```

**Model Selection Considerations:**

The Strands SDK supports various LLM providers. Recommended models for this agent:

- **gpt-4o-mini**: Cost-effective, fast, good for simple weather queries (recommended for development)
- **gpt-4o**: More capable reasoning, better for complex multi-turn conversations
- **claude-3-5-sonnet-20241022**: Excellent tool use, good balance of speed and capability
- **claude-3-5-haiku-20241022**: Fast and cost-effective alternative

The model should be configurable via environment variables or Strands SDK configuration to allow easy switching between models based on deployment needs.

### 2. Weather Tools

Tools are functions that the agent can call to retrieve weather data.

**Tool: get_current_weather**
```python
def get_current_weather(location: str, units: str = "metric") -> WeatherData:
    """
    Retrieve current weather conditions for a location.
    
    Args:
        location: City name, coordinates (lat,lon), or zip code
        units: Temperature units - "metric" (Celsius) or "imperial" (Fahrenheit)
    
    Returns:
        WeatherData object with current conditions
    
    Raises:
        LocationNotFoundError: If location cannot be resolved
        WeatherServiceError: If weather data cannot be retrieved
    """
```

**Tool: get_weather_forecast**
```python
def get_weather_forecast(location: str, days: int = 3, units: str = "metric") -> ForecastData:
    """
    Retrieve weather forecast for a location.
    
    Args:
        location: City name, coordinates (lat,lon), or zip code
        days: Number of days to forecast (1-7)
        units: Temperature units - "metric" or "imperial"
    
    Returns:
        ForecastData object with daily forecasts
    
    Raises:
        LocationNotFoundError: If location cannot be resolved
        InvalidForecastRangeError: If days is out of valid range
        WeatherServiceError: If forecast data cannot be retrieved
    """
```

### 3. Weather Service

The weather service manages API communication, caching, and error handling.

```python
class WeatherService:
    def __init__(self, api_key: str, cache_ttl: int = 600):
        """
        Initialize weather service.
        
        Args:
            api_key: API key for weather provider
            cache_ttl: Cache time-to-live in seconds (default 10 minutes)
        """
        self.api_key = api_key
        self.cache = WeatherCache(ttl=cache_ttl)
        self.api_client = WeatherAPIClient(api_key)
    
    def get_current_weather(self, location: str, units: str) -> WeatherData:
        """Retrieve current weather with caching."""
        cache_key = f"current:{location}:{units}"
        
        # Check cache first
        cached_data = self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        # Fetch from API
        data = self.api_client.fetch_current_weather(location, units)
        
        # Cache the result
        self.cache.set(cache_key, data)
        
        return data
    
    def get_forecast(self, location: str, days: int, units: str) -> ForecastData:
        """Retrieve weather forecast with caching."""
        cache_key = f"forecast:{location}:{days}:{units}"
        
        cached_data = self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        data = self.api_client.fetch_forecast(location, days, units)
        self.cache.set(cache_key, data)
        
        return data
```

### 4. Weather API Client

Handles direct communication with the external weather API provider.

```python
class WeatherAPIClient:
    def __init__(self, api_key: str, base_url: str = "https://api.weatherapi.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
    
    def fetch_current_weather(self, location: str, units: str) -> WeatherData:
        """Fetch current weather from API."""
        endpoint = f"{self.base_url}/current.json"
        params = {
            "key": self.api_key,
            "q": location,
            "aqi": "no"
        }
        
        response = self.session.get(endpoint, params=params, timeout=10)
        
        if response.status_code == 404:
            raise LocationNotFoundError(f"Location not found: {location}")
        elif response.status_code == 401:
            raise AuthenticationError("Invalid API key")
        elif response.status_code == 429:
            raise RateLimitError("API rate limit exceeded")
        elif response.status_code != 200:
            raise WeatherServiceError(f"API error: {response.status_code}")
        
        return self._parse_current_weather(response.json(), units)
    
    def fetch_forecast(self, location: str, days: int, units: str) -> ForecastData:
        """Fetch weather forecast from API."""
        if days < 1 or days > 7:
            raise InvalidForecastRangeError(f"Days must be between 1 and 7, got {days}")
        
        endpoint = f"{self.base_url}/forecast.json"
        params = {
            "key": self.api_key,
            "q": location,
            "days": days,
            "aqi": "no"
        }
        
        response = self.session.get(endpoint, params=params, timeout=10)
        
        if response.status_code == 404:
            raise LocationNotFoundError(f"Location not found: {location}")
        elif response.status_code == 401:
            raise AuthenticationError("Invalid API key")
        elif response.status_code == 429:
            raise RateLimitError("API rate limit exceeded")
        elif response.status_code != 200:
            raise WeatherServiceError(f"API error: {response.status_code}")
        
        return self._parse_forecast(response.json(), units)
```

### 5. Cache Layer

Simple in-memory cache with TTL support.

```python
class WeatherCache:
    def __init__(self, ttl: int = 600):
        self.ttl = ttl
        self.cache = {}
        self.timestamps = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Retrieve cached value if not expired."""
        if key not in self.cache:
            return None
        
        if time.time() - self.timestamps[key] > self.ttl:
            # Expired
            del self.cache[key]
            del self.timestamps[key]
            return None
        
        return self.cache[key]
    
    def set(self, key: str, value: Any) -> None:
        """Store value in cache with current timestamp."""
        self.cache[key] = value
        self.timestamps[key] = time.time()
    
    def clear(self) -> None:
        """Clear all cached data."""
        self.cache.clear()
        self.timestamps.clear()
```

## Data Models

### WeatherData

Represents current weather conditions.

```python
@dataclass
class WeatherData:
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
```

### ForecastDay

Represents a single day's forecast.

```python
@dataclass
class ForecastDay:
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
```

### ForecastData

Represents multi-day forecast data.

```python
@dataclass
class ForecastData:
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
```

### Custom Exceptions

```python
class WeatherAgentError(Exception):
    """Base exception for weather agent errors."""
    pass

class LocationNotFoundError(WeatherAgentError):
    """Raised when a location cannot be resolved."""
    pass

class WeatherServiceError(WeatherAgentError):
    """Raised when weather service encounters an error."""
    pass

class AuthenticationError(WeatherAgentError):
    """Raised when API authentication fails."""
    pass

class RateLimitError(WeatherAgentError):
    """Raised when API rate limit is exceeded."""
    pass

class InvalidForecastRangeError(WeatherAgentError):
    """Raised when forecast days parameter is out of valid range."""
    pass
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Location Resolution

*For any* valid location identifier (city name, coordinates, or zip code), when requesting current weather, the Weather_Agent should successfully return weather data with the correct location information.

**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Invalid Location Error Handling

*For any* invalid or malformed location string, when requesting weather data, the Weather_Agent should return a clear error message without crashing.

**Validates: Requirements 1.5**

### Property 3: Current Weather Response Completeness

*For any* valid location, when requesting current weather, the returned WeatherData should contain all required fields: temperature (both C and F), feels-like temperature (both C and F), condition description, humidity, wind speed and direction, and timestamp.

**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6**

### Property 4: Forecast Response Completeness

*For any* valid location and valid day count (1-7), when requesting a forecast, each ForecastDay should contain all required fields: high/low temperatures (both C and F), condition description, and precipitation probability.

**Validates: Requirements 3.3, 3.4**

### Property 5: Forecast Day Count Accuracy

*For any* valid location and valid day count N (where 1 ≤ N ≤ 7), when requesting a forecast, the returned ForecastData should contain exactly N forecast days.

**Validates: Requirements 3.1, 3.2**

### Property 6: Forecast Range Validation

*For any* day count outside the valid range (less than 1 or greater than 7), when requesting a forecast, the system should raise an InvalidForecastRangeError with an appropriate message.

**Validates: Requirements 3.5**

### Property 7: Cache Effectiveness

*For any* location, when requesting current weather twice within the cache TTL period, the second request should return cached data without making a new API call.

**Validates: Requirements 6.4**

### Property 8: Temperature Unit Display

*For any* weather response containing temperature values, the formatted text should include unit indicators (°C or °F) for all temperature values.

**Validates: Requirements 7.3**

### Property 9: Wind Unit Display

*For any* weather response containing wind speed values, the formatted text should include unit indicators (mph, km/h, or m/s) for wind speed.

**Validates: Requirements 7.4**

### Property 10: Invalid Input Error Messages

*For any* invalid input (empty strings, special characters only, excessively long strings), the Weather_Agent should return an error message explaining what was invalid.

**Validates: Requirements 8.2**

### Property 11: Error Recovery

*For any* error condition (network error, invalid location, API error), after handling the error, the Weather_Agent should successfully process a subsequent valid weather query.

**Validates: Requirements 8.5**

### Property 12: Data Model Serialization Round Trip

*For any* valid WeatherData or ForecastData object, serializing to dictionary then reconstructing should produce an equivalent object with all field values preserved.

**Validates: Requirements 6.1** (ensures data integrity through the system)

## Error Handling

The system implements a layered error handling strategy:

### 1. API Layer Errors

The WeatherAPIClient catches and translates HTTP errors into domain-specific exceptions:

- **404 Not Found** → LocationNotFoundError with user-friendly message
- **401 Unauthorized** → AuthenticationError indicating invalid API key
- **429 Too Many Requests** → RateLimitError with retry guidance
- **Network timeouts** → WeatherServiceError with connectivity message
- **Other HTTP errors** → WeatherServiceError with status code

### 2. Service Layer Errors

The WeatherService handles errors from the API client and adds caching logic:

- Catches all WeatherAgentError subclasses
- Logs error details for debugging
- Returns error information to the tool layer
- Does not cache error responses

### 3. Tool Layer Errors

Weather tools catch exceptions and format them for the agent:

```python
def get_current_weather(location: str, units: str = "metric") -> dict:
    try:
        service = get_weather_service()
        data = service.get_current_weather(location, units)
        return {"success": True, "data": data.to_dict()}
    except LocationNotFoundError as e:
        return {"success": False, "error": "location_not_found", "message": str(e)}
    except RateLimitError as e:
        return {"success": False, "error": "rate_limit", "message": str(e)}
    except WeatherServiceError as e:
        return {"success": False, "error": "service_error", "message": str(e)}
    except Exception as e:
        logger.exception("Unexpected error in get_current_weather")
        return {"success": False, "error": "unexpected", "message": "An unexpected error occurred. Please try again."}
```

### 4. Agent Layer Errors

The Strands agent receives error responses from tools and generates natural language error messages:

- **location_not_found**: "I couldn't find weather data for that location. Please check the spelling or try a different format (e.g., 'London, UK' or '51.5074,-0.1278')."
- **rate_limit**: "I've made too many requests to the weather service. Please try again in a few minutes."
- **service_error**: "The weather service is currently unavailable. Please check your internet connection and try again."
- **unexpected**: "Something unexpected happened. Please try your request again."

### Error Logging

All errors are logged with appropriate severity levels:

- **INFO**: Cache hits/misses, successful API calls
- **WARNING**: Rate limit errors, invalid input
- **ERROR**: API failures, network errors
- **CRITICAL**: Authentication failures, unexpected exceptions

## API Usage Tracking and Monitoring

The weather agent includes comprehensive usage tracking to help users monitor API consumption and associated costs.

### Usage Tracking Components

#### 1. Weather API Request Tracking

The `WeatherAPIClient` class maintains a class-level counter for all API requests:

```python
class WeatherAPIClient:
    _request_count = 0
    
    @classmethod
    def get_request_count(cls) -> int:
        """Get total number of API requests made."""
        return cls._request_count
    
    def _log_api_usage(self, response: requests.Response, endpoint: str) -> None:
        """Log API usage information from response headers."""
        WeatherAPIClient._request_count += 1
        logger.info(f"Weather API request #{self._request_count} to {endpoint}")
        
        # Log rate limit info if available in headers
        if 'X-RateLimit-Limit' in response.headers:
            limit = response.headers.get('X-RateLimit-Limit')
            remaining = response.headers.get('X-RateLimit-Remaining')
            logger.info(f"Weather API rate limit: {remaining}/{limit} requests remaining")
```

**Features:**
- Tracks total requests across the session
- Logs each request with endpoint information
- Extracts and logs rate limit information from response headers (when available)
- Provides class methods to query and reset counters

#### 2. LLM Token Usage Tracking

Token usage is extracted from the Strands SDK's response metrics, which captures data directly from the LLM provider's API response:

```python
# Extract token usage from response
if hasattr(response, 'metrics'):
    metrics = response.metrics.get_summary()
    usage = metrics['accumulated_usage']
    input_tokens = usage.get('inputTokens', 0)
    output_tokens = usage.get('outputTokens', 0)
    total_tokens = usage.get('totalTokens', 0)
```

**Token counts are provided by:**
- OpenAI API: Returns `prompt_tokens`, `completion_tokens`, `total_tokens` in every response
- Anthropic API: Returns similar usage information
- Strands SDK: Aggregates and exposes this through the metrics interface

#### 3. Cost Estimation

Costs are calculated based on current pricing for the selected model:

```python
# gpt-4o-mini pricing (as of implementation)
input_cost = (input_tokens / 1_000_000) * 0.150   # $0.150 per 1M tokens
output_cost = (output_tokens / 1_000_000) * 0.600  # $0.600 per 1M tokens
total_cost = input_cost + output_cost
```

**Pricing by model:**
- **gpt-4o-mini**: $0.150 / $0.600 per 1M input/output tokens
- **gpt-4o**: $2.50 / $10.00 per 1M input/output tokens
- **claude-3-5-haiku**: $0.80 / $4.00 per 1M input/output tokens
- **claude-3-5-sonnet**: $3.00 / $15.00 per 1M input/output tokens

### Usage Display

#### Single Query Mode

After each query, a usage summary is displayed:

```
============================================================
📊 API Usage Summary
============================================================
🌤️  Weather API requests: 1
🤖 LLM API usage:
   - Input tokens: 2,330
   - Output tokens: 147
   - Total tokens: 2,477
   - Estimated cost: $0.000438
⏱️  Total latency: 0ms (0.00s)
============================================================
```

#### Interactive Mode

Upon exiting interactive mode, cumulative statistics are shown:

```
============================================================
📊 Session Summary
============================================================
💬 Queries processed: 5
🌤️  Weather API requests: 3
🤖 LLM API usage:
   - Input tokens: 12,450
   - Output tokens: 680
   - Total tokens: 13,130
   - Estimated cost: $0.002275
============================================================
```

### Usage Tracking Benefits

1. **Cost Monitoring**: Users can see exactly how much each query costs
2. **API Efficiency**: Track cache effectiveness by comparing queries to API requests
3. **Budget Control**: Monitor spending in real-time to stay within budget
4. **Optimization**: Identify expensive queries and optimize prompts
5. **Audit Trail**: All requests are logged with timestamps for review

### Implementation Notes

- **Accuracy**: Token counts come directly from the LLM provider's API, ensuring billing accuracy
- **Real-time**: Usage is displayed immediately after each query
- **Session-based**: Counters persist across queries in the same session
- **Logging**: All API calls are logged at INFO level for audit purposes
- **No External Calls**: Usage tracking doesn't make additional API calls

**Validates: Requirements 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7**

## Testing Strategy

The weather agent requires comprehensive testing across multiple layers using both unit tests and property-based tests.

### Unit Testing

Unit tests focus on specific examples, edge cases, and integration points:

**API Client Tests:**
- Test successful API responses with mock data
- Test each error condition (404, 401, 429, timeouts)
- Test response parsing for various weather conditions
- Test coordinate, city name, and zip code formats

**Cache Tests:**
- Test cache hit and miss scenarios
- Test TTL expiration
- Test cache clearing

**Service Layer Tests:**
- Test integration between cache and API client
- Test error propagation from API to service

**Tool Tests:**
- Test tool function signatures and return formats
- Test error response formatting
- Test units parameter handling

**Agent Integration Tests:**
- Test example conversations from Requirement 4 (natural language understanding)
- Test ambiguous location handling (Requirement 1.4)
- Test error scenarios (Requirements 6.2, 6.3, 8.1, 8.3, 8.4)

### Property-Based Testing

Property-based tests verify universal properties across randomized inputs. Each test should run a minimum of 100 iterations.

**Testing Library:** Use `hypothesis` for Python (or equivalent for chosen language)

**Property Test Configuration:**
```python
from hypothesis import given, settings
import hypothesis.strategies as st

@settings(max_examples=100)
@given(location=st.text(min_size=1, max_size=100))
def test_property_name(location):
    # Test implementation
    pass
```

**Property Test Tags:**
Each property test must include a comment tag referencing the design property:
```python
# Feature: weather-agent, Property 1: Location Resolution
```

**Property Tests to Implement:**

1. **Property 1 - Location Resolution**: Generate random valid city names, coordinates, and zip codes; verify weather data is returned with correct location
2. **Property 2 - Invalid Location Handling**: Generate random invalid location strings; verify error messages are returned
3. **Property 3 - Current Weather Completeness**: For random valid locations, verify all required fields are present in WeatherData
4. **Property 4 - Forecast Completeness**: For random valid locations and day counts, verify all required fields in ForecastDay objects
5. **Property 5 - Forecast Day Count**: For random valid day counts (1-7), verify returned forecast has exactly that many days
6. **Property 6 - Forecast Range Validation**: For random invalid day counts (<1 or >7), verify InvalidForecastRangeError is raised
7. **Property 7 - Cache Effectiveness**: For random locations, verify second request within TTL uses cache
8. **Property 8 - Temperature Unit Display**: For random weather responses, verify temperature unit indicators are present
9. **Property 9 - Wind Unit Display**: For random weather responses, verify wind unit indicators are present
10. **Property 10 - Invalid Input Errors**: For random invalid inputs, verify error messages are returned
11. **Property 11 - Error Recovery**: For random error conditions followed by valid requests, verify system continues functioning
12. **Property 12 - Serialization Round Trip**: For random WeatherData/ForecastData objects, verify to_dict() then reconstruction preserves all values

### Test Data Generators

For property-based testing, implement generators for:

- **Valid city names**: Sample from known cities list
- **Valid coordinates**: Generate lat (-90 to 90) and lon (-180 to 180)
- **Valid zip codes**: Generate valid format zip codes
- **Invalid locations**: Generate strings with special characters, empty strings, very long strings
- **Weather data objects**: Generate random but valid WeatherData and ForecastData instances
- **Day counts**: Generate integers in various ranges (valid and invalid)

### Integration Testing

Test the complete flow from user query to response:

1. Mock the external weather API
2. Send natural language queries to the agent
3. Verify correct tools are called with correct parameters
4. Verify responses contain expected information
5. Verify error handling in end-to-end scenarios

### Testing Priorities

1. **Critical Path**: Location resolution, current weather retrieval, response formatting
2. **Error Handling**: All error conditions must be tested
3. **Caching**: Verify cache behavior to ensure API efficiency
4. **Data Integrity**: Serialization and data model validation
5. **Natural Language**: Example-based tests for common query patterns
