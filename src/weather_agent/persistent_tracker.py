"""Persistent usage tracking that saves to JSON file."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class PersistentUsageTracker:
    """Track API usage across program invocations with JSON persistence."""
    
    def __init__(self, storage_path: Optional[str] = None):
        """Initialize persistent usage tracker.
        
        Args:
            storage_path: Path to JSON file for storing usage data.
                         Defaults to ~/.weather_agent_usage.json
        """
        if storage_path is None:
            # Default to user's home directory
            home = Path.home()
            self.storage_path = home / ".weather_agent_usage.json"
        else:
            self.storage_path = Path(storage_path)
        
        # Load existing data or initialize new
        self.data = self._load_data()
    
    def _load_data(self) -> Dict[str, Any]:
        """Load usage data from JSON file.
        
        Returns:
            Dictionary with usage statistics
        """
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    logger.info(f"Loaded usage data from {self.storage_path}")
                    return data
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Failed to load usage data: {e}. Starting fresh.")
                return self._initialize_data()
        else:
            logger.info("No existing usage data found. Creating new tracker.")
            return self._initialize_data()
    
    def _initialize_data(self) -> Dict[str, Any]:
        """Initialize empty usage data structure.
        
        Returns:
            Dictionary with initialized counters
        """
        return {
            "total_invocations": 0,
            "total_queries": 0,
            "total_weather_api_requests": 0,
            "total_llm_input_tokens": 0,
            "total_llm_output_tokens": 0,
            "total_llm_tokens": 0,
            "total_estimated_cost": 0.0,
            "first_used": None,
            "last_used": None,
            "invocations": []
        }
    
    def _save_data(self) -> None:
        """Save usage data to JSON file."""
        try:
            # Ensure parent directory exists
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write to file with pretty formatting
            with open(self.storage_path, 'w') as f:
                json.dump(self.data, f, indent=2)
            
            logger.info(f"Saved usage data to {self.storage_path}")
        except IOError as e:
            logger.error(f"Failed to save usage data: {e}")
    
    def record_invocation(
        self,
        queries: int,
        weather_requests: int,
        input_tokens: int,
        output_tokens: int,
        total_tokens: int,
        estimated_cost: float,
        mode: str = "single"
    ) -> None:
        """Record a program invocation with its usage statistics.
        
        Args:
            queries: Number of queries processed
            weather_requests: Number of Weather API requests made
            input_tokens: LLM input tokens used
            output_tokens: LLM output tokens used
            total_tokens: Total LLM tokens used
            estimated_cost: Estimated cost in USD
            mode: Execution mode ("single" or "interactive")
        """
        timestamp = datetime.now().isoformat()
        
        # Update totals
        self.data["total_invocations"] += 1
        self.data["total_queries"] += queries
        self.data["total_weather_api_requests"] += weather_requests
        self.data["total_llm_input_tokens"] += input_tokens
        self.data["total_llm_output_tokens"] += output_tokens
        self.data["total_llm_tokens"] += total_tokens
        self.data["total_estimated_cost"] += estimated_cost
        
        # Update timestamps
        if self.data["first_used"] is None:
            self.data["first_used"] = timestamp
        self.data["last_used"] = timestamp
        
        # Record this invocation
        invocation_record = {
            "timestamp": timestamp,
            "mode": mode,
            "queries": queries,
            "weather_api_requests": weather_requests,
            "llm_input_tokens": input_tokens,
            "llm_output_tokens": output_tokens,
            "llm_total_tokens": total_tokens,
            "estimated_cost": estimated_cost
        }
        
        self.data["invocations"].append(invocation_record)
        
        # Keep only last 100 invocations to prevent file from growing too large
        if len(self.data["invocations"]) > 100:
            self.data["invocations"] = self.data["invocations"][-100:]
        
        # Save to file
        self._save_data()
        
        logger.info(f"Recorded invocation: {queries} queries, {weather_requests} weather requests, "
                   f"{total_tokens} tokens, ${estimated_cost:.6f}")
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all-time usage statistics.
        
        Returns:
            Dictionary with usage summary
        """
        return {
            "total_invocations": self.data["total_invocations"],
            "total_queries": self.data["total_queries"],
            "total_weather_api_requests": self.data["total_weather_api_requests"],
            "total_llm_input_tokens": self.data["total_llm_input_tokens"],
            "total_llm_output_tokens": self.data["total_llm_output_tokens"],
            "total_llm_tokens": self.data["total_llm_tokens"],
            "total_estimated_cost": self.data["total_estimated_cost"],
            "first_used": self.data["first_used"],
            "last_used": self.data["last_used"],
            "average_cost_per_invocation": (
                self.data["total_estimated_cost"] / self.data["total_invocations"]
                if self.data["total_invocations"] > 0 else 0
            ),
            "average_queries_per_invocation": (
                self.data["total_queries"] / self.data["total_invocations"]
                if self.data["total_invocations"] > 0 else 0
            )
        }
    
    def print_summary(self) -> None:
        """Print formatted all-time usage summary."""
        summary = self.get_summary()
        
        print("\n" + "="*60)
        print("📈 All-Time Usage Statistics")
        print("="*60)
        print(f"🔢 Total invocations: {summary['total_invocations']}")
        print(f"💬 Total queries: {summary['total_queries']}")
        print(f"🌤️  Total Weather API requests: {summary['total_weather_api_requests']}")
        print(f"🤖 Total LLM tokens: {summary['total_llm_tokens']:,}")
        print(f"   - Input: {summary['total_llm_input_tokens']:,}")
        print(f"   - Output: {summary['total_llm_output_tokens']:,}")
        print(f"💰 Total estimated cost: ${summary['total_estimated_cost']:.6f}")
        
        if summary['total_invocations'] > 0:
            print(f"\n📊 Averages:")
            print(f"   - Cost per invocation: ${summary['average_cost_per_invocation']:.6f}")
            print(f"   - Queries per invocation: {summary['average_queries_per_invocation']:.1f}")
        
        if summary['first_used']:
            print(f"\n📅 First used: {summary['first_used']}")
        if summary['last_used']:
            print(f"📅 Last used: {summary['last_used']}")
        
        print(f"\n💾 Data stored in: {self.storage_path}")
        print("="*60)
    
    def reset(self) -> None:
        """Reset all usage statistics (keeps the file but clears data)."""
        self.data = self._initialize_data()
        self._save_data()
        logger.info("Usage statistics reset")
    
    def get_recent_invocations(self, count: int = 10) -> list:
        """Get the most recent invocations.
        
        Args:
            count: Number of recent invocations to return
            
        Returns:
            List of recent invocation records
        """
        return self.data["invocations"][-count:]
