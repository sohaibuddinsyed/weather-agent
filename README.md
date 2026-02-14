# Weather Agent

An AI-powered conversational weather agent built with the Strands SDK. Get current weather conditions and forecasts for any location worldwide through natural language interactions.

## Features

- 🌍 **Global Coverage**: Weather data for any location worldwide (city names, coordinates, zip codes)
- 💬 **Natural Language**: Ask questions conversationally - no commands to memorize
- 🌡️ **Current Conditions**: Temperature, humidity, wind, "feels like", and more
- 📅 **Forecasts**: Multi-day weather predictions with precipitation probability
- ⚡ **Smart Caching**: Efficient API usage with intelligent caching
- 🛡️ **Error Resilient**: Graceful error handling with helpful messages
- 📊 **Usage Tracking**: Real-time monitoring of API requests, token usage, and costs
- 💰 **Cost Transparency**: See exactly how much each query costs

## Prerequisites

Before setting up the weather agent, you'll need:

### 1. Weather API Key (Required)

**Recommended Provider: WeatherAPI.com**
- Free tier: 1 million calls/month
- Sign up: https://www.weatherapi.com/signup.aspx
- Cost: Free tier available, paid plans start at $4/month

**Alternative Providers:**
- OpenWeatherMap
- Tomorrow.io
- Visual Crossing

### 2. LLM API Key (Required)

Choose one based on your preferred model:

**Option A: OpenAI (gpt-4o-mini, gpt-4o)**
- Sign up: https://platform.openai.com/signup
- Cost: gpt-4o-mini ~$0.15 per 1M input tokens, $0.60 per 1M output tokens
- Requires credit card for API access

**Option B: Anthropic (Claude)**
- Sign up: https://console.anthropic.com/
- Cost: Claude 3.5 Haiku ~$0.80 per 1M input tokens, $4.00 per 1M output tokens
- Requires credit card for API access

### 3. Python 3.10+

Ensure you have Python 3.10 or higher installed (required by Strands SDK):
```bash
python --version
```

If you don't have Python 3.10+, you can install it using `uv`:
```bash
# Install uv (Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create a virtual environment with Python 3.10
uv venv --python 3.10

# Activate the environment
source .venv/bin/activate  # On Linux/Mac
# .venv\Scripts\activate  # On Windows
```

## Installation

### Step 1: Clone or Download

```bash
git clone <repository-url>
cd weather-agent
```

Or download and extract the ZIP file.

### Step 2: Set Up Python Environment (Required)

The Strands SDK requires Python 3.10 or higher. Use `uv` to create a virtual environment:

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment with Python 3.10
uv venv --python 3.10

# Activate it
source .venv/bin/activate  # On Linux/Mac
# .venv\Scripts\activate  # On Windows
```

**Alternative (if you have Python 3.10+ already installed):**
```bash
python3.10 -m venv .venv
source .venv/bin/activate  # On Linux/Mac
```

### Step 3: Install Dependencies

Install the required packages using `uv` (recommended) or `pip`:

```bash
# Using uv (recommended - faster)
uv pip install strands-agents requests python-dotenv openai

# Or using pip
pip install strands-agents requests python-dotenv openai

# For development (includes pytest, hypothesis, coverage tools)
uv pip install pytest hypothesis pytest-cov
```

**Note**: The `strands-agents` package requires Python 3.10+. If you get an error, ensure you're using the correct Python version in your virtual environment.

### Step 4: Acquire API Keys

#### Weather API Key (WeatherAPI.com)

1. Go to https://www.weatherapi.com/signup.aspx
2. Create a free account with your email
3. Verify your email address
4. Log in to your dashboard at https://www.weatherapi.com/my/
5. Copy your API key from the dashboard
6. Free tier includes 1 million calls/month (more than enough for development)

#### LLM API Key (OpenAI)

1. Go to https://platform.openai.com/signup
2. Create an account or sign in
3. Add a payment method (required for API access)
4. Go to https://platform.openai.com/api-keys
5. Click "Create new secret key"
6. Give it a name (e.g., "Weather Agent")
7. Copy the key immediately (you won't see it again)
8. Set up usage limits to control costs:
   - Go to https://platform.openai.com/account/limits
   - Set a monthly budget (e.g., $5-10 for development)

**Alternative: Anthropic Claude**

1. Go to https://console.anthropic.com/
2. Create an account
3. Add a payment method
4. Go to API Keys section
5. Create a new API key
6. Copy and save the key securely

### Step 5: Configure Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` with your favorite text editor and add your API keys:

```bash
# Required: Weather API
WEATHER_API_KEY=your_actual_weatherapi_key_here

# Required: LLM API (choose one)
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx  # If using OpenAI
# ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx  # If using Claude

# Optional: Configuration
WEATHER_API_BASE_URL=https://api.weatherapi.com/v1  # default, can be changed
WEATHER_CACHE_TTL=600  # cache duration in seconds (default: 10 minutes)
AGENT_MODEL=gpt-4o-mini  # model to use (default: gpt-4o-mini)
```

**Important**: Never commit your `.env` file to version control. It's already in `.gitignore`.

### Step 6: Verify Installation

Test that everything is set up correctly:

```bash
# Make sure your virtual environment is activated
source .venv/bin/activate  # On Linux/Mac

# Run a test query
python3 -m src.weather_agent.main --query "What's the weather in Paris?"
```

If you see weather information for Paris with temperature, conditions, and other details, you're all set! 🎉

**Expected output:**
```
The current weather in Paris, France is as follows:
- Temperature: 0.2°C (32.4°F)
- Feels Like: -2.2°C (28.0°F)
- Condition: Clear 🌤️
- Humidity: 80%
- Wind: 7.2 km/h (4.5 mph) from the NNE
...
```

## Usage

### Interactive Mode

Start a conversation with the weather agent:

```bash
# Make sure your virtual environment is activated
source .venv/bin/activate  # On Linux/Mac

# Start interactive mode
python3 -m src.weather_agent.main
```

Example conversations:

**Current Weather:**
```
You: What's the weather like in London?
Agent: The current weather in London, UK is partly cloudy with a temperature 
       of 15°C (59°F). It feels like 14°C. Humidity is at 72% with light 
       winds from the southwest at 15 km/h.

You: How about in New York?
Agent: In New York, NY, it's currently sunny and 22°C (72°F). Feels like 21°C 
       with 45% humidity. Winds are calm at 8 km/h from the north.
```

**Weather Forecasts:**
```
You: Will it rain tomorrow in Seattle?
Agent: Tomorrow in Seattle has a 75% chance of rain with temperatures 
       ranging from 10°C to 14°C. Expect cloudy conditions with showers 
       throughout the day.

You: What's the weather forecast for this weekend in Miami?
Agent: Here's the weekend forecast for Miami:
       
       Saturday: Partly cloudy, 28-32°C (82-90°F), 20% chance of rain
       Sunday: Sunny, 29-33°C (84-91°F), 10% chance of rain
       
       Perfect beach weather!
```

**Using Different Location Formats:**
```
You: Weather for 90210
Agent: In Beverly Hills, CA (90210), it's currently 25°C (77°F) and sunny...

You: What's the weather at 51.5074,-0.1278?
Agent: At those coordinates (London, UK), the current weather is...

You: Weather in Tokyo, Japan
Agent: In Tokyo, Japan, it's currently 18°C (64°F) with clear skies...
```

**Follow-up Questions:**
```
You: What's the weather in Paris?
Agent: The current weather in Paris, France is...

You: How about tomorrow?
Agent: Tomorrow in Paris, the forecast shows...

You: And the day after?
Agent: For the day after tomorrow in Paris...
```

To exit interactive mode, type `exit`, `quit`, or press `Ctrl+C`.

### Single Query Mode

Get weather for a specific query without entering interactive mode:

```bash
# Current weather
python3 -m src.weather_agent.main --query "What's the weather in Tokyo?"

# Forecast
python3 -m src.weather_agent.main --query "Will it rain this weekend in London?"

# Using coordinates
python3 -m src.weather_agent.main --query "Weather at 40.7128,-74.0060"
```

### Python API Usage

You can also use the weather agent programmatically in your Python code:

```python
from src.weather_agent.agent import create_weather_agent
from src.weather_agent.service import WeatherService
import os

# Option 1: Use the full agent
agent = create_weather_agent()
response = agent("What's the weather in Paris?")

# Extract the response text
if hasattr(response, 'message') and response.message:
    for content_block in response.message.content:
        if hasattr(content_block, 'text'):
            print(content_block.text)

# Option 2: Use the weather service directly
service = WeatherService(
    api_key=os.getenv("WEATHER_API_KEY"),
    cache_ttl=600
)

# Get current weather
weather = service.get_current_weather("London", units="metric")
print(f"Temperature: {weather.temperature_c}°C")
print(f"Condition: {weather.condition}")

# Get forecast
forecast = service.get_forecast("Tokyo", days=3, units="metric")
for day in forecast.forecast_days:
    print(f"{day.date}: {day.min_temp_c}°C - {day.max_temp_c}°C")
```

## Project Structure

```
weather-agent/
├── src/
│   └── weather_agent/
│       ├── __init__.py
│       ├── agent.py           # Strands agent configuration
│       ├── main.py            # CLI entry point
│       ├── models.py          # Data models (WeatherData, ForecastData)
│       ├── exceptions.py      # Custom exceptions
│       ├── cache.py           # Cache layer
│       ├── api_client.py      # Weather API client
│       ├── service.py         # Weather service layer
│       ├── tools.py           # Agent tool functions
│       └── formatters.py      # Response formatting utilities
├── tests/
│   ├── unit/              # Unit tests
│   ├── property/          # Property-based tests
│   └── integration/       # Integration tests
├── config/
│   └── logging.conf       # Logging configuration
├── .env.example           # Example environment variables
├── .env                   # Your environment variables (not in git)
├── pyproject.toml         # Project dependencies
└── README.md              # This file
```

## Running Tests

Run all tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=src/weather_agent --cov-report=html
```

Run only unit tests:
```bash
pytest tests/unit/
```

Run property-based tests:
```bash
pytest tests/property/
```

## Cost Estimation

For typical usage (1000 weather queries per month):

- **Weather API**: Free (well within 1M calls/month limit)
- **LLM API** (gpt-4o-mini): ~$0.50-2.00/month
- **Total**: Under $5/month for moderate usage

## API Usage Tracking

The weather agent automatically tracks and displays API usage to help you monitor consumption and costs.

### What's Tracked

After each query, you'll see:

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

### Understanding the Metrics

**Weather API Requests:**
- Shows how many calls were made to WeatherAPI.com
- Cached queries don't count as new requests
- Free tier allows 1 million requests/month

**LLM Token Usage:**
- **Input tokens**: Your prompt + system instructions + tool definitions
- **Output tokens**: The agent's response text
- **Total tokens**: Sum of input and output
- Token counts come directly from OpenAI's API (100% accurate for billing)

**Estimated Cost:**
- Calculated using current pricing for your model
- gpt-4o-mini: $0.150 per 1M input tokens, $0.600 per 1M output tokens
- Helps you track spending in real-time

**Latency:**
- Total time for the agent to process your query
- Includes LLM calls and tool executions

### Interactive Mode Session Summary

When you exit interactive mode, you'll see cumulative statistics:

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

This helps you understand:
- How many queries you made in the session
- Cache effectiveness (fewer API requests than queries = good caching)
- Total token consumption and cost for the session

### Cost Control Tips

1. **Use caching**: Repeated queries for the same location use cached data (no Weather API calls)
2. **Be concise**: Shorter prompts use fewer input tokens
3. **Monitor regularly**: Check the usage summary after each query
4. **Set OpenAI limits**: Configure spending limits in your OpenAI dashboard
5. **Use gpt-4o-mini**: Much cheaper than gpt-4o for most weather queries

### Persistent Usage Tracking

All usage data is automatically saved to `~/.weather_agent_usage.json` and persists across program invocations.

**What's tracked:**
- Total number of times you've run the program
- Total queries processed
- Total API requests made (Weather API and LLM)
- Total tokens consumed
- Total estimated costs
- Individual invocation history (last 100 runs)

**View your usage file:**
```bash
cat ~/.weather_agent_usage.json
```

**Example usage file:**
```json
{
  "total_invocations": 5,
  "total_queries": 8,
  "total_weather_api_requests": 6,
  "total_llm_tokens": 16310,
  "total_estimated_cost": 0.002847,
  "first_used": "2026-02-14T10:30:00.000000",
  "last_used": "2026-02-14T15:45:30.123456",
  "invocations": [...]
}
```

**Reset your usage statistics:**
```bash
rm ~/.weather_agent_usage.json
```

The file is automatically created on first run and updated after each invocation.

## Troubleshooting

### Installation Issues

#### "Python 3.10+ required"
- Strands SDK requires Python 3.10 or higher
- Use `uv` to create a virtual environment with Python 3.10:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  uv venv --python 3.10
  source .venv/bin/activate
  ```
- Verify Python version: `python --version`

#### "No module named 'strands'"
- Install strands-agents: `uv pip install strands-agents`
- Make sure you're in the activated virtual environment
- Check Python version is 3.10+: `python --version`

#### "No module named 'openai'"
- Install openai package: `uv pip install openai`
- Required for OpenAI model provider

#### "pip: command not found"
- Use `uv pip` instead of `pip` if you're using uv
- Or ensure Python is installed: `python --version`
- Try using `python -m pip` instead of `pip`
- On some systems, use `pip3` instead of `pip`

#### "No module named 'src'"
- Run commands from the project root directory
- Use `python3 -m src.weather_agent.main` (not `python -m weather_agent.main`)
- Verify you're in the correct directory: `ls src/weather_agent/`

#### Permission errors during installation
- Use a virtual environment (recommended)
- Or install with `pip install --user`
- On Linux/Mac, avoid using `sudo pip`

### API Key Issues

#### "Invalid API key" or "Authentication failed"
- Verify your API keys are correctly set in `.env`
- Ensure there are no extra spaces or quotes around the keys
- Check that you're using the correct key for your chosen provider
- For OpenAI: Key should start with `sk-proj-` or `sk-`
- For Anthropic: Key should start with `sk-ant-`
- For WeatherAPI: Key is a 32-character alphanumeric string

#### "Environment variable not found"
- Ensure `.env` file exists in the project root
- Check that variable names match exactly (case-sensitive)
- Try loading manually: `export WEATHER_API_KEY=your_key` (Linux/Mac)
- Or: `set WEATHER_API_KEY=your_key` (Windows)

#### "API key not working after setup"
- Restart your terminal/shell after editing `.env`
- Deactivate and reactivate your virtual environment
- Verify the key is active in your API provider dashboard

### Location Issues

#### "Location not found" error
Try different location formats:
- City name: `"London"` or `"London, UK"`
- City with state: `"Austin, Texas"` or `"Austin, TX"`
- Coordinates: `"51.5074,-0.1278"` (latitude,longitude)
- Zip code: `"90210"` (US) or `"SW1A 1AA"` (UK)
- Check spelling of location names
- Use more specific names for small cities: `"Springfield, Illinois"`

#### Ambiguous location names
- Add country or state: `"Paris, France"` vs `"Paris, Texas"`
- Use coordinates for precise locations
- The agent will ask for clarification if needed

### API and Network Issues

#### "Rate limit exceeded" error
- You've exceeded your API quota for the current period
- Wait a few minutes before trying again
- Check your usage in the API provider dashboard
- Consider upgrading your weather API plan for higher limits
- Verify caching is enabled: check `WEATHER_CACHE_TTL` in `.env`
- Default cache is 10 minutes (600 seconds)

#### "Connection timeout" or "Network error"
- Check your internet connection
- Verify the weather API service is operational: https://www.weatherapi.com/
- Check if you're behind a proxy or firewall
- Try increasing timeout in code if on slow connection
- Verify API base URL is correct in `.env`

#### "Service unavailable" error
- The weather API service may be temporarily down
- Check service status at your provider's status page
- Try again in a few minutes
- Consider configuring a backup weather provider

### Runtime Issues

#### Agent gives incorrect or outdated weather
- Check if cache TTL is too long (default: 600 seconds)
- Clear cache by restarting the agent
- Verify your system clock is correct
- Check the timestamp in weather responses

#### Agent doesn't understand my question
- Try rephrasing with explicit location: `"What's the weather in Paris?"`
- Use simpler sentence structure
- Specify time period clearly: `"tomorrow"`, `"this weekend"`, `"next 3 days"`
- Check that you're using a capable LLM model (gpt-4o-mini or better)

#### Slow response times
- First query is always slower (cache warming)
- Subsequent queries for same location should be faster (cached)
- Check your internet connection speed
- Consider using a faster LLM model
- Reduce cache TTL if memory is a concern

#### "Unexpected error occurred"
- Check logs for detailed error messages
- Verify all dependencies are installed: `uv pip install strands-agents requests python-dotenv openai`
- Try with a fresh virtual environment
- Check Python version: requires 3.10+
- Ensure you're running from project root directory

### Testing Issues

#### Tests fail with "API key not found"
- Set environment variables before running tests
- Or create `.env` file with test API keys
- Load environment: `source .venv/bin/activate`
- Some tests may require valid API keys

#### Property-based tests take too long
- Reduce `max_examples` in test configuration
- Default is 100 iterations per property test
- Edit test files to adjust iteration count

#### Import errors in tests
- Install dev dependencies: `uv pip install pytest hypothesis pytest-cov`
- Ensure you're running tests from project root
- Check that `__init__.py` files exist in test directories
- Verify Python 3.10+ is being used

### Configuration Issues

#### Can't change model or settings
- Edit `.env` file with correct variable names
- Restart the agent after changing `.env`
- Check that model name is valid for your LLM provider
- Valid OpenAI models: `gpt-4o-mini`, `gpt-4o`, `gpt-4-turbo`
- Valid Anthropic models: `claude-3-5-sonnet-20241022`, `claude-3-5-haiku-20241022`

#### Cache not working
- Verify `WEATHER_CACHE_TTL` is set (default: 600)
- Check that you're querying the same location with same parameters
- Location format must match exactly: `"London"` ≠ `"London, UK"`
- Cache is in-memory and clears when agent restarts

### Getting Help

If you're still experiencing issues:

1. **Check the logs**: Look for detailed error messages in console output
2. **Review the design document**: `.kiro/specs/weather-agent/design.md`
3. **Verify requirements**: `.kiro/specs/weather-agent/requirements.md`
4. **Test with minimal example**:
   ```bash
   python -m src.weather_agent.main --query "weather in London"
   ```
5. **Check API provider status pages**:
   - WeatherAPI: https://www.weatherapi.com/
   - OpenAI: https://status.openai.com/
   - Anthropic: https://status.anthropic.com/

6. **Enable debug logging**: Edit `config/logging.conf` to set level to DEBUG
7. **Open an issue**: Include error messages, Python version, and steps to reproduce

## Development

### Adding New Features

1. Update requirements in `.kiro/specs/weather-agent/requirements.md`
2. Update design in `.kiro/specs/weather-agent/design.md`
3. Add tasks to `.kiro/specs/weather-agent/tasks.md`
4. Implement with tests

### Code Style

This project follows PEP 8 style guidelines. Format code with:
```bash
black src/ tests/
```

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

## Support

For issues or questions:
- Check the troubleshooting section above
- Review the design document in `.kiro/specs/weather-agent/design.md`
- Open an issue on the project repository
