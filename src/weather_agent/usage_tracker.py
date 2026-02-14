"""Usage tracking utilities for monitoring API consumption."""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class UsageTracker:
    """Track API usage across the weather agent session."""
    
    def __init__(self):
        """Initialize usage tracker."""
        self.total_weather_requests = 0
        self.total_llm_input_tokens = 0
        self.total_llm_output_tokens = 0
        self.total_llm_tokens = 0
        self.query_count = 0
    
    def record_query(self, weather_requests: int, llm_usage: Dict[str, int]) -> None:
        """Record usage for a single query.
        
        Args:
            weather_requests: Number of weather API requests made
            llm_usage: Dictionary with 'inputTokens', 'outputTokens', 'totalTokens'
        """
        self.query_count += 1
        self.total_weather_requests += weather_requests
        self.total_llm_input_tokens += llm_usage.get('inputTokens', 0)
        self.total_llm_output_tokens += llm_usage.get('outputTokens', 0)
        self.total_llm_tokens += llm_usage.get('totalTokens', 0)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get usage summary.
        
        Returns:
            Dictionary with usage statistics
        """
        # Calculate estimated cost for gpt-4o-mini
        # Prices: $0.150 per 1M input tokens, $0.600 per 1M output tokens
        input_cost = (self.total_llm_input_tokens / 1_000_000) * 0.150
        output_cost = (self.total_llm_output_tokens / 1_000_000) * 0.600
        total_cost = input_cost + output_cost
        
        return {
            'queries': self.query_count,
            'weather_requests': self.total_weather_requests,
            'llm_input_tokens': self.total_llm_input_tokens,
            'llm_output_tokens': self.total_llm_output_tokens,
            'llm_total_tokens': self.total_llm_tokens,
            'estimated_cost': total_cost
        }
    
    def print_summary(self) -> None:
        """Print formatted usage summary."""
        if self.query_count == 0:
            return
        
        summary = self.get_summary()
        
        print("\n" + "="*60)
        print("📊 Session Summary")
        print("="*60)
        print(f"💬 Queries processed: {summary['queries']}")
        print(f"🌤️  Weather API requests: {summary['weather_requests']}")
        
        if summary['llm_total_tokens'] > 0:
            print(f"🤖 LLM API usage:")
            print(f"   - Input tokens: {summary['llm_input_tokens']:,}")
            print(f"   - Output tokens: {summary['llm_output_tokens']:,}")
            print(f"   - Total tokens: {summary['llm_total_tokens']:,}")
            print(f"   - Estimated cost: ${summary['estimated_cost']:.6f}")
        
        print("="*60)
    
    def reset(self) -> None:
        """Reset all counters to zero."""
        self.total_weather_requests = 0
        self.total_llm_input_tokens = 0
        self.total_llm_output_tokens = 0
        self.total_llm_tokens = 0
        self.query_count = 0
