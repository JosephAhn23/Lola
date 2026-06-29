"""
Local-only configuration for running the Travel Concierge completely offline.

This module:
1. Disables Tavily search (uses mock instead)
2. Configures Ollama as the LLM backend
3. Uses local Redis for memory
4. Replaces Azure OpenAI with Ollama's OpenAI-compatible API
"""

import os
from typing import Dict, Any
from openai import OpenAI

# ============================================================================
# LOCAL LLM SETUP - Uses Ollama's OpenAI-compatible endpoint
# ============================================================================

def get_local_llm_client() -> OpenAI:
    """Get OpenAI client configured to use local Ollama instead."""
    return OpenAI(
        api_key="ollama",  # Ollama doesn't require a real key
        base_url="http://localhost:11434/v1"
    )


# ============================================================================
# MOCK TAVILY SEARCH - Fallback when API is disabled
# ============================================================================

def mock_search_general(query: str) -> Dict[str, Any]:
    """
    Mock search for activities, attractions, dining.
    In real usage, this would call Tavily. For local mode, we return mock data.
    """
    print(f"🔍 [LOCAL MODE] Mock search: {query}")

    return {
        "results": [
            {
                "title": f"Top activities for: {query}",
                "snippet": f"Based on your interest in {query}, here are some popular activities and attractions.",
                "link": "local://search/1"
            }
        ],
        "extractions": [
            f"Popular destinations and activities related to {query}",
            "Dining recommendations",
            "Cultural attractions"
        ]
    }


def mock_search_logistics(query: str, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
    """
    Mock search for flights, hotels, transport.
    In real usage, this would call Tavily. For local mode, we return mock data.
    """
    print(f"🔍 [LOCAL MODE] Mock logistics search: {query}")

    return {
        "results": [
            {
                "title": f"Travel options for: {query}",
                "snippet": f"Here are typical flight, hotel, and transport options for {query}.",
                "link": "local://search/logistics/1"
            }
        ],
        "extractions": [
            "Typical flight options and times",
            "Hotel availability and pricing",
            "Ground transportation options"
        ]
    }


# ============================================================================
# CONFIGURATION
# ============================================================================

LOCAL_CONFIG = {
    "llm": {
        "endpoint": "http://localhost:11434/v1",
        "model": "gpt-oss:20b",
        "temperature": 0.7,
    },
    "redis": {
        "url": "redis://localhost:6379"
    },
    "mem0": {
        "cloud": False,
        "use_local": True,
        "vector_store": "redis",
        "embedding_model": "text-embedding-3-small",  # Still uses OpenAI, but local Ollama can't do embeddings
    },
    "search": {
        "enabled": False,
        "use_mock": True,
    }
}


# ============================================================================
# ENVIRONMENT SETUP
# ============================================================================

def setup_local_environment():
    """Configure environment for local-only mode."""
    os.environ["LOCAL_MODE"] = "true"
    os.environ["LOCAL_LLM_ENDPOINT"] = "http://localhost:11434/v1"
    os.environ["TAVILY_API_KEY"] = "disabled"
    os.environ["REDIS_URL"] = "redis://localhost:6379"

    print("✅ Local environment configured")
    print(f"   LLM: Ollama at http://localhost:11434/v1")
    print(f"   Model: gpt-oss:20b")
    print(f"   Redis: {os.environ.get('REDIS_URL')}")
    print(f"   Search: Mock (disabled)")


# ============================================================================
# STARTUP CHECKS
# ============================================================================

def check_local_services() -> bool:
    """Verify that local services are running."""
    import socket

    print("\n🔍 Checking local services...\n")

    # Check Ollama
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 11434))
        sock.close()
        if result == 0:
            print("✅ Ollama is running on http://localhost:11434")
        else:
            print("❌ Ollama is NOT running on port 11434")
            print("   Start it with: ollama serve")
            return False
    except Exception as e:
        print(f"❌ Failed to check Ollama: {e}")
        return False

    # Check Redis
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 6379))
        sock.close()
        if result == 0:
            print("✅ Redis is running on localhost:6379")
        else:
            print("❌ Redis is NOT running on port 6379")
            print("   Start it with: docker run --name redis-travel -p 6379:6379 -d redis:8.0.3")
            return False
    except Exception as e:
        print(f"❌ Failed to check Redis: {e}")
        return False

    print("\n✅ All local services are ready!\n")
    return True


if __name__ == "__main__":
    setup_local_environment()
    check_local_services()
